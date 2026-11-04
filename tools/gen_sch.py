"""Generate the initial DPI-1L schematic (DPI-1L.kicad_sch) from a netlist description.

The schematic uses short wire stubs + net labels on every pin (no long wires),
power symbols for supply nets and no-connect flags on unused pins.
This script made rev 1.0 and is kept up to date (rev 1.1, 1.2): it regenerates the schematic as it is.
Run:  python tools/gen_sch.py
"""
import os
import uuid as _uuid
from sexpr import Sym as S, parse, dump, find, findall

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLIB = 'C:/Program Files/KiCad/10.0/share/kicad/symbols/'
PROJECT = 'DPI-1L'
NS = _uuid.UUID('5a91d1a0-0000-4000-8000-44504931004c')


def uid(*k):
    return str(_uuid.uuid5(NS, '/'.join(map(str, k))))


ROOT_UUID = uid('root')
POWER_NETS = {'+5V', '+3V3', 'GND'}
STUB = 2.54

# ----------------------------------------------------------------------------- library handling
_libcache = {}


def _lib(name):
    if name not in _libcache:
        if name == 'SAPI':
            path = os.path.join(ROOT, 'lib', 'SAPI.kicad_sym')
        else:
            path = KLIB + name + '.kicad_sym'
        _libcache[name] = {s[1]: s for s in findall(parse(open(path, encoding='utf8').read()), 'symbol')}
    return _libcache[name]


def lib_symbol(lib_id):
    """Return flattened symbol (list) named lib_id for the schematic lib_symbols section."""
    lib, name = lib_id.split(':')
    syms = _lib(lib)
    s = syms[name]
    ext = find(s, 'extends')
    if ext:
        base = syms[ext[1]]
        props = {p[1]: p for p in findall(s, 'property')}
        out = [S('symbol'), lib_id]
        for x in base[2:]:
            if isinstance(x, list) and x[0] == 'property' and x[1] in props:
                out.append(props.pop(x[1]))
            elif isinstance(x, list) and x[0] == 'symbol':
                out.append([S('symbol'), x[1].replace(ext[1] + '_', name + '_', 1)] + x[2:])
            else:
                out.append(x)
        for p in props.values():
            out.insert(len([y for y in out if not (isinstance(y, list) and y[0] == 'symbol')]), p)
        return _patch(lib_id, out)
    return _patch(lib_id, [S('symbol'), lib_id] + s[2:])


def _patch(lib_id, sym):
    # Pico: AGND (pin 33) is power_out like GND pin 3 -> ERC error when both are tied to GND.
    # AGND is used as plain ground here (GP26-28 are digital SPI), make it passive.
    if lib_id == 'MCU_Module:RaspberryPi_Pico_W':
        for u in findall(sym, 'symbol'):
            for p in findall(u, 'pin'):
                if find(p, 'number')[1] == '33':
                    p[1] = S('passive')
    return sym


def sym_pins(lib_id):
    """pin number -> list of (unit, x, y, angle, name, type, hidden)."""
    s = lib_symbol(lib_id)
    res = {}
    for u in findall(s, 'symbol'):
        parts = u[1].rsplit('_', 2)
        unit, style = int(parts[1]), int(parts[2])
        if style == 2:
            continue
        for p in findall(u, 'pin'):
            at = find(p, 'at')
            num = find(p, 'number')[1]
            res.setdefault(num, []).append(dict(unit=unit, x=float(at[1]), y=float(at[2]), a=int(float(at[3])),
                                                name=find(p, 'name')[1], type=str(p[1]),
                                                hidden=bool(find(p, 'hide'))))
    return res


# ----------------------------------------------------------------------------- schematic objects
items = []          # wires, labels, no_connects, symbols
used_libs = []
pwr_count = [0]
occupied = {}       # stub endpoint -> net (sanity check for accidental shorts)


def r(v):
    return round(v / 1.27) * 1.27


def transform(px, py, rot):
    x, y = px, -py
    for _ in range((rot // 90) % 4):
        x, y = y, -x
    return x, y


def outward(a, rot):
    """unit vector pointing away from the symbol for a pin with lib angle a."""
    dx, dy = {0: (-1, 0), 90: (0, 1), 180: (1, 0), 270: (0, -1)}[a]
    # lib angle given in lib coords (y up). pin at angle 0 extends to +x from connection point,
    # so outward is -x. Angle 90 extends to +y (up) -> outward is down (+y in sch).
    for _ in range((rot // 90) % 4):
        dx, dy = dy, -dx
    return dx, dy


def eff(size=1.27, justify=None, hide=False):
    e = [S('effects'), [S('font'), [S('size'), size, size]]]
    if justify:
        e.append([S('justify')] + [S(j) for j in justify.split()])
    if hide:
        e.append([S('hide'), S('yes')])
    return e


# ref -> (Manufacturer, MPN, Mouser PN)   (Mouser numbers: see docs/navrh.md, verify in the Mouser cart)
PARTS = {
    'A1': ('Raspberry Pi', 'SC1634 (Pico 2 WH)', '358-SC1634'),
    'J3': ('Würth Elektronik', '61304011121 (lámací lišta 1x40)', '710-61304011121'),
    'J4': ('Würth Elektronik', '61304011121 (lámací lišta 1x40)', '710-61304011121'),
    'JP1': ('Würth Elektronik', '61304011121 (lámací lišta 1x40)', '710-61304011121'),
    'JP2': ('Würth Elektronik', '61304011121 (lámací lišta 1x40)', '710-61304011121'),
    'J1': ('Tesla', 'TY 517 62 11', ''),
    'J2': ('Hirose', 'DM3AT-SF-PEJM5', '798-DM3AT-SF-PEJM5'),
    'SW1': ('Omron', 'B3F-3150', '653-B3F-3150'),
    'D1': ('onsemi', '1N5817G', '863-1N5817G'),
    'R1': ('Yageo', 'MFR-25FBF52-330R', '603-MFR-25FBF52-330R'),
    'R2': ('Yageo', 'MFR-25FBF52-4K7', '603-MFR-25FBF52-4K7'),
    'RN1': ('Bourns', '4116R-1-101LF', '652-4116R-1LF-100'),
    'RN2': ('Bourns', '4605X-101-103LF', '652-4605X-1LF-10K'),
    'C1': ('Panasonic', 'EEU-FC1E470H', '667-EEU-FC1E470H'),
    'C2': ('KEMET', 'C322C104K5R5TA', '80-C322C104K5R'),
    'C3': ('KEMET', 'C322C104K5R5TA', '80-C322C104K5R'),
}


def add_symbol(lib_id, ref, value, x, y, rot=0, unit=1, fp='', props=None, ref_at=None, val_at=None,
               in_bom=True, hide_val=False, fields_hidden=False):
    if lib_id not in used_libs:
        used_libs.append(lib_id)
    k = ('sym', ref, unit)
    e = [S('symbol'), [S('lib_id'), lib_id], [S('at'), x, y, rot], [S('unit'), unit],
         [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if in_bom else 'no')],
         [S('on_board'), S('yes')], [S('dnp'), S('no')], [S('uuid'), uid(*k)]]
    ra = ref_at or (x, y - 5)
    va = val_at or (x, y + 5)
    fa = (360 - rot) % 360 if rot in (90, 270) else 0
    e.append([S('property'), 'Reference', ref, [S('at'), ra[0], ra[1], fa],
              eff(justify=ra[2] if len(ra) > 2 else None, hide=fields_hidden)])
    e.append([S('property'), 'Value', value, [S('at'), va[0], va[1], fa],
              eff(justify=va[2] if len(va) > 2 else None, hide=hide_val or fields_hidden)])
    e.append([S('property'), 'Footprint', fp, [S('at'), x, y, 0], eff(hide=True)])
    e.append([S('property'), 'Datasheet', '', [S('at'), x, y, 0], eff(hide=True)])
    props = dict(props or {})
    if ref in PARTS:
        props.update(zip(('Manufacturer', 'MPN', 'Mouser'), PARTS[ref]))
    for kk, vv in props.items():
        e.append([S('property'), kk, vv, [S('at'), x, y, 0], eff(hide=True)])
    for num in sym_pins(lib_id):
        e.append([S('pin'), num, [S('uuid'), uid(*k, 'pin', num)]])
    e.append([S('instances'), [S('project'), PROJECT,
                               [S('path'), '/' + ROOT_UUID, [S('reference'), ref], [S('unit'), unit]]]])
    items.append(e)


def add_wire(x1, y1, x2, y2):
    items.append([S('wire'), [S('pts'), [S('xy'), x1, y1], [S('xy'), x2, y2]],
                  [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), uid('w', x1, y1, x2, y2)]])


def add_label(net, x, y, d):
    ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[d]
    just = 'left bottom' if ang in (0, 90) else 'right bottom'
    items.append([S('label'), net, [S('at'), x, y, ang], eff(justify=just), [S('uuid'), uid('l', net, x, y)]])


def add_power(net, x, y, d):
    if net == 'GND':
        rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
        lib_id = 'power:GND'
    else:
        rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
        lib_id = 'power:' + net
    pwr_count[0] += 1
    ref = '#PWR%03d' % pwr_count[0]
    tx, ty = transform(0, 5.08 if net != 'GND' else -5.08, rot)
    add_symbol(lib_id, ref, net, x, y, rot, ref_at=(x, y), val_at=(x + tx * 0.75, y + ty * 0.75),
               fields_hidden=False)
    # hide reference
    for p in findall(items[-1], 'property'):
        if p[1] == 'Reference':
            p[-1] = eff(hide=True)


def add_noconnect(x, y):
    items.append([S('no_connect'), [S('at'), x, y], [S('uuid'), uid('nc', x, y)]])


def place(lib_id, ref, value, x, y, nets, rot=0, unit=None, fp='', stub=STUB, props=None, ref_at=None,
          val_at=None, hide_val=False, in_bom=True, flags=None):
    """Place symbol and connect pins. nets: pin number -> net name, None = no-connect.
    Power pins of the same net lying next to each other (2.54 mm) are joined by a wire
    and get a single power symbol. flags: pin number -> rotation of a PWR_FLAG at the stub end."""
    pins = sym_pins(lib_id)
    units = {unit} if unit else {1}
    add_symbol(lib_id, ref, value, x, y, rot, unit or 1, fp, props, ref_at, val_at, hide_val=hide_val,
               in_bom=in_bom)
    done = set()
    power_ends = []
    for num, net in nets.items():
        cands = [p for p in pins[num] if p['unit'] in units or p['unit'] == 0]
        if not cands:
            raise ValueError('%s pin %s not in unit %s' % (ref, num, units))
        p = cands[0]
        tx, ty = transform(p['x'], p['y'], rot)
        px, py = r(x + tx), r(y + ty)
        if (px, py) in done:
            continue
        done.add((px, py))
        d = outward(p['a'], rot)
        if net is None:
            add_noconnect(px, py)
            continue
        ex, ey = r(px + d[0] * stub), r(py + d[1] * stub)
        key = (ex, ey)
        if key in occupied and occupied[key] != net:
            raise ValueError('stub collision at %s: %s vs %s (%s.%s)' % (key, occupied[key], net, ref, num))
        occupied[key] = net
        add_wire(px, py, ex, ey)
        if flags and num in flags:
            add_flag(ex, ey, flags[num])
        if net in POWER_NETS:
            power_ends.append((net, d, ex, ey))
        else:
            add_label(net, ex, ey, d)
    # group neighbouring power stubs
    power_ends.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
    groups = []
    for t in power_ends:
        g = groups[-1] if groups else None
        if g and g[-1][0] == t[0] and g[-1][1] == t[1] and abs(g[-1][2] - t[2]) < 0.01 and                 abs(t[3] - g[-1][3] - 2.54) < 0.01 and t[1][1] == 0:
            g.append(t)
        else:
            groups.append([t])
    for g in groups:
        net, d, ex, ey = g[0]
        for a, b in zip(g, g[1:]):
            add_wire(ex, a[3], ex, b[3])
        for t in g[1:-1]:
            items.append([S('junction'), [S('at'), ex, t[3]], [S('diameter'), 0], [S('color'), 0, 0, 0, 0],
                          [S('uuid'), uid('j', ex, t[3])]])
        add_power(net, ex, ey, d)


def add_flag(x, y, rot):
    pwr_count[0] += 1
    add_symbol('power:PWR_FLAG', '#FLG%03d' % pwr_count[0], 'PWR_FLAG', x, y, rot, ref_at=(x, y), val_at=(x, y),
               fields_hidden=True)


# ----------------------------------------------------------------------------- circuit
FP_DIP16 = 'Package_DIP:DIP-16_W7.62mm_Socket'
FP_R = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
FP_C = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
FP_CP = 'Capacitor_THT:CP_Radial_D5.0mm_P2.00mm'

# only I/O port signals are used, the rest of the bus stays unconnected
BUSNET = {
    1: '~{RTL}', 2: '~{HOLD}', 3: 'RDY', 4: None, 5: '~{HLDA}', 6: None, 7: None, 8: '~{RES}',
    9: None, 10: '~{IOR}', 11: None, 12: '~{IOW}', 13: None, 14: None,
    15: '+5V', 16: '+5V', 17: '+5V', 18: '+5V', 19: 'GND', 20: 'GND', 21: None, 22: None,
    23: None, 24: None, 25: None, 26: None, 27: None, 28: None, 29: None, 30: None,
    31: 'D4', 32: 'D3', 33: 'D6', 34: 'D5', 35: 'D2', 36: 'D7', 37: 'D0', 38: 'D1',
    39: 'A1', 40: 'A0', 41: 'A3', 42: 'A2', 43: 'A5', 44: 'A4', 45: 'A7', 46: 'A6',
    47: None, 48: None, 49: None, 50: None, 51: None, 52: None, 53: 'GND', 54: 'GND',
    55: None, 56: None, 57: None, 58: None, 59: None, 60: None, 61: '~{INTA}', 62: '~{INT0}',
}


def add_text(t, x, y, size=1.27):
    items.append([S('text'), t, [S('exclude_from_sim'), S('no')], [S('at'), x, y, 0],
                  eff(size=size), [S('uuid'), uid('t', t, x, y)]])


def build():
    # ---- bus connector
    place('SAPI:SAPI_Bus_62', 'J1', 'SAPI bus (TY 517 6211)', 50.8, 110.49,
          {str(k): v for k, v in BUSNET.items()}, fp='SAPI:FRB_TY5176211_SAPI',
          ref_at=(50.8, 68.58), val_at=(50.8, 152.4))
    add_text('Sbernice SAPI-1 ARB-1C (slot periferie, klic C6)', 50.8, 66.04, 1.5)

    # ---- series resistors D0-D7 (isolated network in DIP16; can be replaced by wire links)
    nets = {}
    for i in range(8):
        nets[str(1 + i)] = 'D%d' % i
        nets[str(16 - i)] = 'PD%d' % i
    place('Device:R_Pack08', 'RN1', '8x 100R', 127.0, 116.84, nets, rot=90, fp=FP_DIP16,
          ref_at=(127.0, 104.14), val_at=(127.0, 129.54))
    add_text('D0-D7 <-> GP0-7, sériové odpory (volitelné, lze nahradit propojkami)', 127.0, 135.89)

    # ---- /RTL series resistor (limits the GPIO current when discharging 20u on JPR-1V)
    place('Device:R', 'R1', '330R', 127.0, 71.12, {'1': '~{P_RTL}', '2': '~{RTL}'}, rot=90, fp=FP_R,
          ref_at=(127.0, 67.31), val_at=(127.0, 74.93))
    add_text('/RTL: GP22 open-drain přes 330R (JPR-1V: 100R + 20u + 10k)', 127.0, 81.28)

    # ---- rev 1.2: /RES pull-down (the bus driver on the JPR-1V is not powered when SAPI is off, /RES would float)
    place('Device:R', 'R2', '4k7', 172.72, 71.12, {'1': '~{RES}', '2': 'GND'}, fp=FP_R,
          ref_at=(175.26, 69.85, 'left'), val_at=(175.26, 72.39, 'left'))
    add_text('/RES pull-down (rev 1.2), volitelný', 165.1, 86.36)

    # ---- Raspberry Pi Pico 2 W
    pico = {'1': 'PD0', '2': 'PD1', '3': 'GND', '4': 'PD2', '5': 'PD3', '6': 'PD4', '7': 'PD5', '8': 'GND',
            '9': 'PD6', '10': 'PD7', '11': 'A0', '12': 'A1', '13': 'GND', '14': 'A2',
            '15': 'A3', '16': 'A4', '17': 'A5', '18': 'GND', '19': 'A6', '20': 'A7',
            '21': '~{IOR}', '22': '~{IOW}', '23': 'GND', '24': 'RDY', '25': 'P_INT0_HOLD', '26': 'P_INTA_HLDA',
            '27': '~{RES}', '28': 'GND', '29': '~{P_RTL}', '30': '~{RUN}', '31': 'SD_SCK', '32': 'SD_MOSI',
            '33': 'GND', '34': 'SD_MISO', '35': None, '36': '+3V3', '37': '3V3_EN', '38': 'GND', '39': 'VSYS',
            '40': 'VBUS'}
    place('MCU_Module:RaspberryPi_Pico_W', 'A1', 'Raspberry Pi Pico 2 W', 228.6, 101.6, pico,
          fp='Module:RaspberryPi_Pico_Common_THT', ref_at=(210.82, 60.96, 'left'), val_at=(233.68, 60.96, 'left'))
    add_text('Pico 2 W v patici (2x dutá lišta 1x20), anténa k přední hraně', 228.6, 146.05)
    add_text('GP0-22 jsou 5V tolerantní (FT) při napájeném IOVDD, GP26-28 ne (jen SD karta)', 228.6, 149.86)
    add_text('RDY, /INT0, /HOLD, /RTL: open-drain (výstup 0, přepíná se směr). Pull-upy jsou na JPR-1V.', 228.6, 153.67)

    # ---- power
    place('Device:D_Schottky', 'D1', '1N5817', 330.2, 63.5, {'2': '+5V', '1': 'VSYS'}, rot=0,
          fp='Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal', ref_at=(330.2, 59.69), val_at=(330.2, 67.31),
          flags={'1': 0})
    place('Device:C_Polarized', 'C1', '47u/25V', 304.8, 68.58, {'1': '+5V', '2': 'GND'}, fp=FP_CP,
          ref_at=(307.34, 67.31, 'left'), val_at=(307.34, 69.85, 'left'), flags={'1': 90})
    place('Device:C', 'C2', '100n', 289.56, 68.58, {'1': '+5V', '2': 'GND'}, fp=FP_C,
          ref_at=(292.1, 67.31, 'left'), val_at=(292.1, 69.85, 'left'))
    add_text('Napájení: +5V sběrnice -> 1N5817 -> VSYS (USB lze připojit současně)', 320.04, 52.07)

    # ---- SD card (optional)
    sd = {'1': 'SD_DAT2', '2': 'GND', '3': 'SD_MOSI', '4': '+3V3', '5': 'SD_SCK', '6': 'GND', '7': 'SD_MISO',
          '8': 'SD_DAT1', 'SH': 'GND'}
    place('Connector:Micro_SD_Card', 'J2', 'microSD (SPI, CS=GND)', 335.28, 124.46, sd,
          fp='Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5', ref_at=(312.42, 109.22, 'left'),
          val_at=(312.42, 142.24, 'left'))
    place('Device:R_Network04', 'RN2', '10k', 299.72, 165.1,
          {'1': '+3V3', '2': 'SD_MOSI', '3': 'SD_MISO', '4': 'SD_DAT1', '5': 'SD_DAT2'},
          fp='Resistor_THT:R_Array_SIP5', ref_at=(292.1, 162.56, 'right'), val_at=(292.1, 165.1, 'right'))
    place('Device:C', 'C3', '100n', 350.52, 160.02, {'1': '+3V3', '2': 'GND'}, fp=FP_C,
          ref_at=(353.06, 158.75, 'left'), val_at=(353.06, 161.29, 'left'))
    add_text('SD karta na SPI1 (GP26-28), CS trvale aktivní, shodně s DPI-1 a MZPico. Volitelně.', 330.2, 101.6)
    add_text('Slot push-push (rev 1.2), kontakt vložené karty nezapojený', 330.2, 105.41)

    # ---- Pico reset button (optional)
    place('Switch:SW_Push', 'SW1', 'RESET Pico', 228.6, 182.88, {'1': '~{RUN}', '2': 'GND'},
          fp='Button_Switch_THT:SW_SPST_Omron_B3F-315x_Angled', ref_at=(228.6, 179.07), val_at=(228.6, 186.69))
    add_text('RESET Pico (s BOOTSEL na Pico = nahrání firmwaru). Volitelné.', 228.6, 173.99)

    # ---- logic analyser headers, parallel to the Pico socket rows (same physical order as the Pico pins)
    place('Connector:Conn_01x20_Pin', 'J3', 'Pico 1-20', 101.6, 228.6,
          {str(i): pico[str(i)] for i in range(1, 21)},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x20_P2.54mm_Vertical',
          ref_at=(101.6, 200.66), val_at=(101.6, 256.54))
    place('Connector:Conn_01x20_Pin', 'J4', 'Pico 40-21', 152.4, 228.6,
          {str(i): pico[str(41 - i)] for i in range(1, 21)},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x20_P2.54mm_Vertical',
          ref_at=(152.4, 200.66), val_at=(152.4, 256.54))
    add_text('Měřicí lišty souběžně s paticí Pico (logický analyzátor), 5,08 mm od řad patice', 127.0, 195.58, 1.5)

    # ---- rev 1.1: mode jumpers - interrupts (INT) or partial bus master for I/O cycles (BM)
    place('Connector_Generic:Conn_01x03', 'JP1', 'INT0 / HOLD', 114.3, 160.02,
          {'1': '~{INT0}', '2': 'P_INT0_HOLD', '3': '~{HOLD}'},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
          ref_at=(114.3, 153.67), val_at=(114.3, 166.37))
    place('Connector_Generic:Conn_01x03', 'JP2', 'INTA / HLDA', 142.24, 160.02,
          {'1': '~{INTA}', '2': 'P_INTA_HLDA', '3': '~{HLDA}'},
          fp='Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
          ref_at=(142.24, 153.67), val_at=(142.24, 166.37))
    add_text('Režim (rev 1.1): propojky 1-2 = přerušení INT0/INTA, 2-3 = bus master pro I/O (HOLD/HLDA)', 127.0, 146.05)
    add_text('Obě propojky přepínat současně, režim je nutné nastavit i ve firmwaru', 127.0, 149.86)


def write():
    build()
    lib_syms = [S('lib_symbols')] + [lib_symbol(l) for l in used_libs]
    sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
           [S('uuid'), ROOT_UUID], [S('paper'), 'A3'],
           [S('title_block'), [S('title'), 'DPI-1L - Raspberry Pi Pico 2 W pro SAPI-1 (light, jen I/O porty)'],
            [S('date'), '2026-11-04'], [S('rev'), '1.2'], [S('company'), 'SAPI-1 / 8bity.cz'],
            [S('comment'), 1, 'Karta na sběrnici ARB-1C (JPR-1V, Z80), bez logických obvodů. Popis: docs/navrh.md'],
            [S('comment'), 2, 'GP0-7 D0-7, GP8-15 A0-7, GP16 /IOR, GP17 /IOW, GP18 RDY'],
            [S('comment'), 3, 'GP19 /INT0 nebo /HOLD (JP1), GP20 /INTA nebo /HLDA (JP2), GP21 /RES, GP22 /RTL, GP26-28 SD']],
           lib_syms] + items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]],
                                [S('embedded_fonts'), S('no')]]
    path = os.path.join(ROOT, 'DPI-1L.kicad_sch')
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write(dump(sch) + '\n')
    print('wrote', path, len(items), 'items')


if __name__ == '__main__':
    write()



"""Create the initial DPI-1L PCB (DPI-1L.kicad_pcb) from the schematic netlist: outline, placement, nets.

Run with KiCad python:  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py
Board coordinates: card 150 x 140 mm placed at (50,50)-(200,190) [KiCad mm, y down].
Bus edge (connector) is x=50, front edge x=200, top edge y=50.
Conversion from Eagle card coordinates (origin bottom-left, y up): kx = 50 + ex, ky = 190 - ey.
"""
import os
import subprocess
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, findall  # noqa: E402
from rules import apply_rules  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KICAD = 'C:/Program Files/KiCad/10.0/'
FPLIB = KICAD + 'share/kicad/footprints/'
CLI = KICAD + 'bin/kicad-cli.exe'

X0, Y0, W, H = 50.0, 50.0, 150.0, 140.0
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


# ----------------------------------------------------------------------------- placement
# ref: (x, y, rotation)  position = footprint origin (pin 1 for THT parts)
PICO_Y = 113.0     # Pico pin 1-20 row (GP0-15), pins 40-21 row is 17.78 mm above
PLACE = {
    'J1': (60.0, 82.5, 0),
    # Pico 2 W: rotated 90 deg, antenna end flush with the front edge (as on DPI-1, 30 mm lower)
    'A1': (150.0, PICO_Y, 90),
    # D0-D7 series resistors (DIP16 socket), pins 1-8 bus side, 16-9 Pico side
    'RN1': (90.0, 121.0, 0),   # rev 1.1: away from the Pico USB plug
    # /RTL series resistor next to bus pin 1
    'R1': (72.0, 82.5, 0),
    # power: bulk + ceramic next to D1 / Pico VSYS (the only +5V load), Schottky next to Pico VSYS (pin 39)
    'C1': (130.5, 81.0, 270),   # rev 1.1: at D1 / Pico VSYS (the only +5V load), not at the bus connector
    'C2': (136.0, 85.5, 0),
    'D1': (146.0, 80.0, 180),
    # logic analyser headers parallel to the Pico socket, 5.08 mm from the rows (room for Dupont plugs)
    'J3': (150.0, PICO_Y + 5.08, 90),           # pin i = Pico pin i (1..20)
    'J4': (150.0, PICO_Y - 17.78 - 5.08, 90),   # pin i = Pico pin 41-i (40..21)
    # rev 1.1 mode jumpers above J4 (GP19 = Pico pin 25, GP20 = pin 26): pin 1 = INT side, pin 3 = BM side
    'JP1': (183.0, 67.0, 0),
    'JP2': (188.0, 67.0, 0),
    # SD card at the front edge below the Pico, card opening at the edge (sticks out ~3 mm)
    'J2': (193.5, 131.0, 270),
    'RN2': (168.0, 145.0, 0),
    'C3': (192.0, 141.5, 0),   # rev 1.1: right below the microSD slot (VDD = pin 4 at the slot edge)
    # Pico reset button at the front edge (plunger ~0.5 mm over the edge)
    'SW1': (194.08, 152.0, 270),
}
DECOUPLE = {}


def decouple_pos(ic):
    raise RuntimeError('no decoupled ICs on DPI-1L')


# ----------------------------------------------------------------------------- netlist
def netlist():
    path = os.path.join(os.environ.get('TEMP', '.'), 'dpi1l_net.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', path,
                    os.path.join(ROOT, 'DPI-1L.kicad_sch')], check=True, capture_output=True)
    t = parse(open(path, encoding='utf8').read())
    comps = {}
    for c in findall(find(t, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        sp = find(find(c, 'sheetpath'), 'tstamps')[1]
        ts = find(c, 'tstamps')[1]
        fields = {}
        fl = find(c, 'fields')
        for f in (findall(fl, 'field') if fl else []):
            fields[find(f, 'name')[1]] = f[-1] if len(f) > 2 else ''
        comps[ref] = dict(value=find(c, 'value')[1], fp=find(c, 'footprint')[1], path=sp + ts, fields=fields)
    nets = {}
    for n in findall(find(t, 'nets'), 'net'):
        name = find(n, 'name')[1]
        for node in findall(n, 'node'):
            nets[(find(node, 'ref')[1], find(node, 'pin')[1])] = name
    return comps, nets


def load_fp(fpid):
    lib, name = fpid.split(':')
    if lib == 'SAPI':
        path = os.path.join(ROOT, 'lib', 'SAPI.pretty')
    else:
        path = FPLIB + lib + '.pretty'
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError('footprint not found ' + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def seg(board, x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1))
    s.SetEnd(P(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(mm(w))
    board.Add(s)


def text(board, t, x, y, size=1.5, layer=pcbnew.F_SilkS, thick=0.25, rot=0, justify=None):
    tx = pcbnew.PCB_TEXT(board)
    tx.SetText(t)
    tx.SetPosition(P(x, y))
    tx.SetLayer(layer)
    tx.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    tx.SetTextThickness(mm(thick))
    tx.SetTextAngleDegrees(rot)
    if justify == 'left':
        tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif justify == 'right':
        tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS:
        tx.SetMirrored(True)
    board.Add(tx)
    return tx


# antenna notch (cut-out under the Pico 2 W antenna), from footprint keep-out zone
NOTCH = (191.0, 97.0, 111.2)   # x start, y top, y bottom (to the front edge x=200)


def outline(board):
    x1, y1, x2, y2 = X0, Y0, X0 + W, Y0 + H
    nx, ny1, ny2 = NOTCH
    pts = [(x1, y1), (x2, y1), (x2, ny1), (nx, ny1), (nx, ny2), (x2, ny2), (x2, y2), (x1, y2), (x1, y1)]
    for a, b in zip(pts, pts[1:]):
        seg(board, a[0], a[1], b[0], b[1])


def label(net):
    n = net.lstrip('/')
    if n.startswith('~{') and n.endswith('}'):
        n = '/' + n[2:-1]
    if n.startswith('PD'):          # Pico side of RN1 = data bus
        n = 'D' + n[2:]
    return {'SD_SCK': 'SCK', 'SD_MOSI': 'MOSI', 'SD_MISO': 'MISO', '3V3_EN': 'EN', '/P_RTL': '/RTL',
            '+3V3': '3V3', 'P_INT0_HOLD': 'INT0/HOLD', 'P_INTA_HLDA': 'INTA/HLDA'}.get(n, n)


def pin_labels(board, nets):
    """Signal names next to every pin of the analyser headers (rotated, pointing away from the Pico)."""
    for ref, side in (('J3', 1), ('J4', -1)):
        x0, y0, _ = PLACE[ref]
        for i in range(1, 21):
            n = nets.get((ref, str(i)))
            t = label(n) if n and not n.startswith('unconnected') else 'NC'
            text(board, t, x0 + 2.54 * (i - 1), y0 + side * 1.6, 0.8, thick=0.12, rot=90,
                 justify='right' if side > 0 else 'left')


def main():
    comps, nets = netlist()
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    netinfo = {}
    for name in sorted(set(nets.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni

    for ref, c in comps.items():
        fp = load_fp(c['fp'])
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH(c['path']))
        for k, v in c['fields'].items():
            if k not in ('Footprint', 'Datasheet', 'Description') and isinstance(v, str):
                fp.SetField(k, v)
                fld = fp.GetField(k)
                if fld:
                    fld.SetVisible(False)
        board.Add(fp)
        if ref in DECOUPLE:
            x, y, rot = decouple_pos(DECOUPLE[ref])
        elif ref in PLACE:
            x, y, rot = PLACE[ref]
        else:
            raise RuntimeError('no placement for ' + ref)
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            n = nets.get((ref, pad.GetNumber()))
            if n:
                pad.SetNet(netinfo[n])
    outline(board)
    pin_labels(board, nets)

    # texts
    text(board, 'SAPI-1  DPI-1L', 157.0, 172.0, 3.0, thick=0.5)
    text(board, 'Raspberry Pi Pico 2 W interface (light, I/O)', 157.0, 176.5, 1.5)
    text(board, 'rev 1.1  2026-10  8bity.cz', 157.0, 179.8, 1.2, thick=0.18)
    # mode jumpers: 1-2 = interrupts, 2-3 = bus master (both jumpers in the same position)
    text(board, 'INT', 185.5, 64.6, 1.0, thick=0.15)
    text(board, 'BM', 185.5, 74.6, 1.0, thick=0.15)
    text(board, 'INT0', 180.7, 67.0, 0.8, thick=0.12, justify='right')
    text(board, 'HOLD', 180.7, 72.08, 0.8, thick=0.12, justify='right')
    text(board, 'INTA', 190.3, 67.0, 0.8, thick=0.12, justify='left')
    text(board, 'HLDA', 190.3, 72.08, 0.8, thick=0.12, justify='left')
    text(board, 'USB', 140.0, 104.1, 1.2, thick=0.18)
    # card name along the bus edge above the connector, like the original SAPI cards (AND-1Z ...)
    text(board, 'DPI-1L', 53.2, 63.0, 3.0, rot=-90, thick=0.5)
    text(board, 'anténa', 196.5, 104.1, 1.0, rot=90, thick=0.15)
    rx, ry, _ = PLACE['RN1']
    text(board, 'RN1: 8x100R, nebo propojky', rx + 3.81, ry + 23.0, 1.0, thick=0.15)

    path = os.path.join(ROOT, 'DPI-1L.kicad_pcb')
    apply_rules(board)
    pcbnew.SaveBoard(path, board)
    print('saved', path, 'footprints', len(comps), 'nets', len(netinfo))


if __name__ == '__main__':
    main()

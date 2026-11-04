"""DPI-1L rev 1.1 -> rev 1.2, made on the existing routed board (no autorouter, signal tracks stay as they are).

    "C:/Program Files/KiCad/10.0/bin/python.exe" tools/rev12_pcb.py [--dry] [--out file.kicad_pcb]

- 4 copper layers: In1.Cu GND (whole board), In2.Cu split: +5V on the left (J1, C1, C2, D1), +3V3 on the right
  (Pico pin 36, J4, RN2, C3, J2). THT pads connect to the planes with thermal reliefs.
- All tracks and vias of GND, +5V and +3V3 go away (the planes and the outer GND pours carry them).
- J2: Hirose DM3AT-SF-PEJM5 (push-push) instead of Molex 104031-0811. Its contacts are at the back, so the slot
  moves down along the edge (the F.Cu keepouts under its body must stay clear of the A4-A7 diagonals) and the SD
  lines from RN2 and SCK from the Pico are drawn again only next to it. C3 moves under the slot.
- R2 4k7 pull-down on /RES next to J1 (pad 1 on the /RES track, pad 2 GND plane); may stay unfitted.
- C1 fields as in the schematic (EEU-FC1E470H), the revision on the silkscreen.
Runs only on the rev 1.1 board (2 layers); --dry places J2 on a copy and prints its pads.
"""
import os
import sys
import uuid

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'DPI-1L.kicad_pcb')
FPLIB = 'C:/Program Files/KiCad/10.0/share/kicad/footprints/'
NS = uuid.UUID('5a91d1a0-0000-4000-8000-44504931004c')       # the same as tools/gen_sch.py

# J2 (Hirose DM3AT-SF-PEJM5): centre and rotation; the card opening points to the right board edge (x = 200)
J2_AT, J2_ROT = (191.10, 137.50), 90
X_SCK, X_PWR, X_DAT2 = 179.20, 180.70, 181.90               # via columns left of the J2 contact row
C3_AT = (184.50, 147.40)                                     # under the slot, above SW1
R2_PAD1 = (76.50, 90.00)                                     # on the /RES track J1.8 -> Pico, pad 2 10.16 mm below
SPLIT_X = 156.0                                              # In2: +5V left of it, +3V3 right of it,
BAND = (140.0, 88.0, 126.0)                                  # ... and +3V3 also in x >= 140, y 88-126 (see below)
W_SIG, W_PWR = 0.25, 0.40
VIA_SIG, VIA_PWR = (0.70, 0.35), (0.70, 0.35)

MM = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))


def xy(v):
    return v.x / 1e6, v.y / 1e6


def path(ref):
    return pcbnew.KIID_PATH('/' + str(uuid.uuid5(NS, 'sym/%s/1' % ref)))


def set_fields(f, fields):
    for name, value in fields.items():
        new = not f.HasField(name)
        f.SetField(name, value)
        if new:
            fl = f.GetField(name)
            fl.SetVisible(False)
            fl.SetLayer(pcbnew.F_Fab)
            fl.SetPosition(f.GetPosition())


def fp(b, ref):
    return next(f for f in b.GetFootprints() if f.GetReference() == ref)


def load_fp(lib, name):
    f = pcbnew.FootprintLoad(FPLIB + lib + '.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    return f


def main():
    dry = '--dry' in sys.argv
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PCB
    b = pcbnew.LoadBoard(PCB)
    if b.GetCopperLayerCount() != 2:
        sys.exit('the board is not rev 1.1 (2 layers): nothing done')
    net = {n: b.FindNet(n) for n in ('GND', '+5V', '+3V3', '/~{RES}', '/SD_SCK', '/SD_MOSI', '/SD_MISO',
                                     '/SD_DAT1', '/SD_DAT2')}

    # BOARD.Delete, not Remove: after Remove the SWIG wrappers return untyped objects (KiCad 10.0.8)
    old, c1, c3 = fp(b, 'J2'), fp(b, 'C1'), fp(b, 'C3')
    j2 = load_fp('Connector_Card', 'microSD_HC_Hirose_DM3AT-SF-PEJM5')
    r2 = load_fp('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')

    # ---- J2: the new slot with the nets and the symbol link of the old one
    j2.SetPosition(P(*J2_AT))
    j2.SetOrientationDegrees(J2_ROT)
    nets_by_pad = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    for p in j2.Pads():
        if p.GetNumber() in nets_by_pad and p.GetNumber() not in ('9', '10'):
            p.SetNet(nets_by_pad[p.GetNumber()])
    pads = {}
    for p in j2.Pads():
        pads.setdefault(p.GetNumber(), []).append(xy(p.GetPosition()))
    if dry:
        for k in sorted(pads, key=lambda s: (len(s), s)):
            print('J2 pad %-3s %s' % (k, ' '.join('(%.2f, %.2f)' % v for v in pads[k])))
        return
    j2.SetReference('J2')
    j2.SetValue(old.GetValue())
    j2.SetPath(path('J2'))
    j2.Reference().SetPosition(old.Reference().GetPosition())
    j2.SetLocalClearance(MM(0.2))            # the Hirose pads 8 and 9 (card detect, unused) are 0.25 mm apart
    set_fields(j2, {'Manufacturer': 'Hirose', 'MPN': 'DM3AT-SF-PEJM5', 'Mouser': '798-DM3AT-SF-PEJM5'})
    b.Delete(old)
    b.Add(j2)

    # ---- copper layers
    b.SetCopperLayerCount(4)
    ls = b.GetEnabledLayers()
    ls.AddLayer(pcbnew.In1_Cu)
    ls.AddLayer(pcbnew.In2_Cu)
    b.SetEnabledLayers(ls)
    b.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)
    b.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_POWER)
    # the antenna keepout of the Pico holds for the inner layers too (in the library it is on all copper layers;
    # the nut keepouts of the FRB connector stay on the outer layers only)
    for f in b.GetFootprints():
        for z in f.Zones():
            zl = z.GetLayerSet()
            if z.GetIsRuleArea() and z.GetZoneName().startswith('Antenna'):
                zl.AddLayer(pcbnew.In1_Cu)
                zl.AddLayer(pcbnew.In2_Cu)
                z.SetLayerSet(zl)

    # ---- tracks: supplies away, SD lines next to the slot away
    def drop(t):
        n = t.GetNetname()
        if n in ('GND', '+5V', '+3V3'):
            return True
        if n in ('/SD_DAT1', '/SD_DAT2'):
            return True
        if n in ('/SD_MOSI', '/SD_MISO'):
            return t.Type() != pcbnew.PCB_VIA_T and t.GetLayer() == pcbnew.F_Cu
        if n == '/SD_SCK':                                           # the end next to the old slot
            return min(t.GetStart().x, t.GetEnd().x) > MM(160.5) and min(t.GetStart().y, t.GetEnd().y) > MM(130.0)
        return False
    for t in [t for t in b.GetTracks() if drop(t)]:
        b.Delete(t)

    def track(layer, n, w, *pts):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetLayer(layer)
            t.SetNet(net[n])
            t.SetWidth(MM(w))
            t.SetStart(P(*a))
            t.SetEnd(P(*c))
            b.Add(t)

    def via(n, at, size):
        v = pcbnew.PCB_VIA(b)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetPosition(P(*at))
        v.SetWidth(MM(size[0]))
        v.SetDrill(MM(size[1]))
        v.SetNet(net[n])
        b.Add(v)

    px = pads['1'][0][0]
    y = {k: pads[k][0][1] for k in ('1', '2', '3', '4', '5', '6', '7', '8')}
    # MOSI, MISO, DAT1 from RN2 on F.Cu: 45 degrees up as before, then straight into the pad
    for n, x0, k in (('/SD_MOSI', 170.54, '3'), ('/SD_MISO', 173.08, '7'), ('/SD_DAT1', 175.62, '8')):
        track(pcbnew.F_Cu, n, W_SIG, (x0, 145.00), (x0 + 145.00 - y[k], y[k]), (px, y[k]))
    # DAT2 (top pad) from RN2 pin 5 on B.Cu right of the via columns, up, via, F.Cu into the pad
    track(pcbnew.B_Cu, '/SD_DAT2', W_SIG, (178.16, 145.00), (X_DAT2, 145.00), (X_DAT2, y['1']))
    via('/SD_DAT2', (X_DAT2, y['1']), VIA_SIG)
    track(pcbnew.F_Cu, '/SD_DAT2', W_SIG, (X_DAT2, y['1']), (px, y['1']))
    # SCK: the B.Cu line from the Pico ends at x = X_SCK, down, via, F.Cu into the pad
    track(pcbnew.B_Cu, '/SD_SCK', W_SIG, (160.73, 131.18), (X_SCK, 131.18), (X_SCK, y['5']))
    via('/SD_SCK', (X_SCK, y['5']), VIA_SIG)
    track(pcbnew.F_Cu, '/SD_SCK', W_SIG, (X_SCK, y['5']), (px, y['5']))
    # supply pads of the slot: via to the plane next to each
    for n, k in (('GND', '2'), ('+3V3', '4'), ('GND', '6')):
        via(n, (X_PWR, y[k]), VIA_PWR)
        track(pcbnew.F_Cu, n, W_PWR, (X_PWR, y[k]), (px, y[k]))
    sh = min(pads['SH'], key=lambda v: v[0] + v[1])                  # the shield pad next to the contact row
    via('GND', (X_PWR, sh[1]), VIA_PWR)
    track(pcbnew.F_Cu, 'GND', W_PWR, (X_PWR, sh[1]), sh)

    # ---- C3 under the slot, R2 on /RES, C1 fields
    c3.SetPosition(P(*C3_AT))
    r2.SetPosition(P(*R2_PAD1))
    r2.SetOrientationDegrees(-90)
    r2.SetReference('R2')
    r2.SetValue('4k7')
    r2.SetPath(path('R2'))
    set_fields(r2, {'Manufacturer': 'Yageo', 'MPN': 'MFR-25FBF52-4K7', 'Mouser': '603-MFR-25FBF52-4K7'})
    for p in r2.Pads():
        p.SetNet(net['/~{RES}'] if p.GetNumber() == '1' else net['GND'])
    b.Add(r2)
    set_fields(c1, {'MPN': 'EEU-FC1E470H', 'Mouser': '667-EEU-FC1E470H'})
    for d in b.GetDrawings():
        if d.GetClass() == 'PCB_TEXT' and d.GetText() == 'rev 1.1  2026-10  8bity.cz':
            d.SetText('rev 1.2  2026-11  8bity.cz')

    # ---- planes: copies of the outer GND pour settings
    ref = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer() == pcbnew.F_Cu][0]

    def plane(layer, n, pts):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer)
        z.SetNet(net[n])
        z.SetPadConnection(ref.GetPadConnection())
        z.SetMinThickness(ref.GetMinThickness())
        z.SetThermalReliefGap(ref.GetThermalReliefGap())
        z.SetThermalReliefSpokeWidth(ref.GetThermalReliefSpokeWidth())
        z.SetIslandRemovalMode(ref.GetIslandRemovalMode())
        o = z.Outline()
        o.NewOutline()
        for a, c in pts:
            o.Append(MM(a), MM(c))
        b.Add(z)
    # The pad rows of the Pico and of J3/J4 cross the whole right part (antipads leave no gap between the pins),
    # so the +3V3 plane goes round their left ends: a band x >= BAND[0] between y BAND[1] and BAND[2].
    L, T, R, B, S, (bx, by0, by1) = 50.3, 50.3, 199.7, 189.7, SPLIT_X, BAND
    plane(pcbnew.In1_Cu, 'GND', ((L, T), (R, T), (R, B), (L, B)))
    plane(pcbnew.In2_Cu, '+3V3', ((S + 0.5, T), (R, T), (R, B), (S + 0.5, B), (S + 0.5, by1), (bx, by1), (bx, by0),
                                  (S + 0.5, by0)))
    plane(pcbnew.In2_Cu, '+5V', ((L, T), (S - 0.5, T), (S - 0.5, by0 - 1), (bx - 1, by0 - 1), (bx - 1, by1 + 1),
                                 (S - 0.5, by1 + 1), (S - 0.5, B), (L, B)))

    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(out)
    print('saved', out)


if __name__ == '__main__':
    main()

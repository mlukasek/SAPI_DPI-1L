"""Generate a Mouser BOM (CSV for Mouser BOM Tool) from the schematic fields + parts not in the schematic.

Run:  python tools/gen_bom.py   -> production/DPI-1L_BOM_Mouser.csv
Symbol fields used: Manufacturer, MPN, Mouser (set in tools/gen_sch.py PARTS).
"""
import csv
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse, find, findall  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = 'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
HEADER_PN = '710-61304011121'   # break-away strip 1x40, pins counted below

# parts not present in the schematic (sockets, shunts) - (Mouser, Mfr, MPN, qty, description, refs)
EXTRA = [
    ('571-1-2199298-4', 'TE Connectivity', '1-2199298-4', 1, 'Patice DIP-16 300 mil (RN1, nebo propojky)', 'RN1'),
    ('200-SSW12001GS', 'Samtec', 'SSW-120-01-G-S', 2, 'Dutinková lišta 1x20 2,54 mm (patice Pico)', 'A1'),
    ('200-SNT100BKT', 'Samtec', 'SNT-100-BK-T', 2, 'Zkratovací propojka (jumper) 2,54 mm, volba režimu INT/BM', 'JP1,JP2'),
]


DESC = {
    '653-B3F-3150': 'Tlačítko pravoúhlé (RESET Pico), volitelné',
    '358-SC1634': 'Raspberry Pi Pico 2 WH (s kolíkovými lištami)',
    '667-EEU-FC1E470H': 'Elektrolyt 47u/25V 5x11, rozteč 2,0 (Panasonic FC, 105 °C)',
    '80-C322C104K5R': 'Keramický 100n/50V X7R, rozteč 5,08',
    '652-4116R-1LF-100': 'Odporová síť 8x 100R izolovaná DIP16 (volitelné, jinak propojky)',
    '798-DM3AT-SF-PEJM5': 'Slot microSD push-push (SMD), volitelný',
    '603-MFR-25FBF52-4K7': 'Rezistor 4k7 (pull-down /RES), volitelný',
    '652-4605X-1LF-10K': 'Odporová síť 4x 10k SIP5 (pull-upy SD), jen se SD',
    '': 'Konektor FRB 62 pin vidlice úhlová – sehnat jinde (vintage, např. ave-electro.cz)',
}


def main():
    net = os.path.join(os.environ.get('TEMP', '.'), 'dpi1l_bom.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net,
                    os.path.join(ROOT, 'DPI-1L.kicad_sch')], check=True, capture_output=True)
    t = parse(open(net, encoding='utf8').read())
    rows = {}
    header_pins = 0
    header_refs = []
    missing = []
    for c in findall(find(t, 'components'), 'comp'):
        ref = find(c, 'ref')[1]
        value = find(c, 'value')[1]
        fp = find(c, 'footprint')[1] if find(c, 'footprint') else ''
        fields = {}
        fl = find(c, 'fields')
        for f in (findall(fl, 'field') if fl else []):
            fields[find(f, 'name')[1]] = f[-1] if len(f) > 2 else ''
        mouser = fields.get('Mouser', '')
        if mouser == HEADER_PN:
            n = int(fp.split('1x')[1][:2]) if '1x' in fp else 2
            header_pins += n
            header_refs.append(ref)
            continue
        key = mouser or ('-' + fields.get('MPN', value))
        r = rows.setdefault(key, dict(mouser=mouser, mfr=fields.get('Manufacturer', ''),
                                      mpn=fields.get('MPN', ''), qty=0, desc=value, refs=[]))
        r['qty'] += 1
        r['refs'].append(ref)
        if not mouser:
            missing.append(ref)
    out = os.path.join(ROOT, 'production', 'DPI-1L_BOM_Mouser.csv')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['Mouser Part Number', 'Manufacturer', 'Manufacturer Part Number', 'Quantity',
                    'Description', 'References'])
        for r in sorted(rows.values(), key=lambda r: r['refs'][0]):
            w.writerow([r['mouser'], r['mfr'], r['mpn'], r['qty'], DESC.get(r['mouser'], r['desc']),
                        ','.join(r['refs'])])
        strips = math.ceil(header_pins / 40)
        if strips:
            w.writerow([HEADER_PN, 'Würth Elektronik', '61304011121', strips,
                        'Kolíková lišta 1x40 2,54 mm, lámací (%d pinů potřeba)' % header_pins, ','.join(header_refs)])
        for m, mfr, mpn, q, d, refs in EXTRA:
            w.writerow([m, mfr, mpn, q, d, refs])
    print('wrote', out)
    if missing:
        print('without Mouser PN:', ', '.join(missing))


if __name__ == '__main__':
    main()

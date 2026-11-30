# Výrobní data DPI-1L (JLCPCB)

**Rev 1.2 (2026-11-04).** `DPI-1L_rev1.2_JLCPCB_gerber.zip` nahrát na https://cart.jlcpcb.com/quote (obsah zipu je
i ve složce `gerber/`). BOM pro Mouser je pro rev 1.2.

Rev 1.1 (2026-10-02, dvouvrstvá, vyrobená a ověřená) přidala propojky JP1/JP2 (režim INT/BM, /HOLD a /HLDA). Rev 1.0
byla objednána 2026-10-01. Data obou starších revizí jsou v historii gitu.

## Parametry objednávky

| Parametr | Hodnota |
|---|---|
| Base material | FR-4 |
| Layers | 4 (rev 1.2; rev 1.1 2), skladba podle JLCPCB (standardní JLC04161H-7628) |
| Dimensions | 150 × 140 mm (načte se ze zipu) |
| PCB Thickness | 1.6 mm |
| Min via hole / diameter | 0.3 mm / 0.6 mm (použito 0.35 / 0.7) |
| Min track / spacing | 6/6 mil (použito 0.25 / 0.3, u microSD 0.2) |
| Inner copper | 0.5 oz (plochy GND a +5V / +3V3, bez cest) |
| Surface finish | HASL lead-free (nebo ENIG kvůli SMD microSD) |
| Castellated / Gold fingers | ne |
| Mark on PCB | „Remove Mark“, nebo nechat náhodně |

## Obsah

- Gerber: F/B Cu, In1/In2 Cu (`.g1`, `.g2`), F/B Mask, F/B Silkscreen (s odečtenou maskou), F/B Paste, Edge.Cuts (Protel přípony, bez X2)
- Vrtání: Excellon mm, `DPI-1L-PTH.drl` (prokovené), `DPI-1L-NPTH.drl` (2× M1,6 pro konektor FRB)
- Mapy vrtání (`*-drl_map.gbr`), job file

Osazení se dělá ručně (vše THT, jen microSD SMD). Slot microSD (Hirose DM3AT-SF-PEJM5) má JLCPCB jako díl
C114218, takže jde nechat osadit i u JLCPCB (jediný SMD díl).

## 3D model

`DPI-1L.step` je 3D model osazené desky (KiCad, `kicad-cli pcb export step`), třeba pro kontrolu výšky v kleci.
Náhledy jsou v `docs/DPI-1L_3d.png` a `docs/DPI-1L_3d_bottom.png`.

## BOM pro Mouser

`DPI-1L_BOM_Mouser.xlsx` (nebo `.csv`) se nahrává do Mouser BOM Tool (https://www.mouser.com/bom/). Obsahuje i díly,
které nejsou ve schématu: patici DIP-16 pro RN1, dutinkové lišty pod Pico a 2 zkratovací propojky pro JP1/JP2. Měřicí
lišty J3/J4 se lámou z jedné lišty 1×40. Oba soubory i tabulku v README generuje skript `python tools/gen_bom.py`
z polí Manufacturer, MPN a Mouser ve schématu (XLSX bez dalších knihoven, `tools/xlsx.py`).

- Všechna čísla ověřená na cz.mouser.com 2026-11-30, všechny díly skladem (cena v README, oddíl Součástky).

- Čísla 4116R (652-4116R-1LF-100), 330R a patice DIP-16 (571-1-2199298-4) jsou odvozená z řady, potvrdí je košík Mouseru.
  Ostatní jsou převzatá z DPI-1.
- Konektor FRB TY 517 62 11 Mouser nemá, mají ho místní prodejci.
- Volitelné díly: J2 + RN2 + C3 (microSD), SW1 (RESET Pico), J3/J4 (měřicí lišty), RN1 (místo něj propojky v patici),
  R2 (pull-down /RES, rev 1.2).
- Nová čísla rev 1.2 ověřená na cz.mouser.com 2026-11-04: 798-DM3AT-SF-PEJM5 (16 001 ks, 90,50 Kč). 4k7
  (603-MFR-25FBF52-4K7) je z objednávky DPI-1.
  JP1/JP2 osadit vždy, případně je nahradit drátovou propojkou ve zvoleném režimu.

Regenerace (KiCad 10):
```
kicad-cli pcb export gerbers DPI-1L.kicad_pcb -o production/gerber --layers "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" --subtract-soldermask --no-x2 --check-zones
kicad-cli pcb export drill DPI-1L.kicad_pcb -o production/gerber/ --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format gerberx2
```
Pak zabalit obsah `production/gerber/` do zipu.

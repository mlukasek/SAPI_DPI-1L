# SAPI_DPI-1L
Light verze desky DPI-1: připojení Raspberry Pi Pico 2 W k počítačovému systému SAPI-1.

**DPI-1L** je karta na vnitřní sběrnici SAPI-1 (ARB-1C, CPU deska JPR-1V se Z80), na které je jen Pico 2 W,
konektor sběrnice a pár pasivních dílů. Logické obvody na ní nejsou. Pico má přímo na GPIO
A0–A7, D0–D7, /IOR, /IOW, RDY (WAIT), /RES a /RTL a podle propojek buď přerušení /INT0 a /INTA, nebo /HOLD a /HLDA
(rev 1.1: částečný bus master pro I/O cykly, např. přístup k RAM disku ZRMD-1). Umí tedy emulovat libovolné **I/O porty**,
ne paměť. Využívá toho, že GPIO RP2350 jsou při napájení 5V tolerantní. Volitelně se osazuje slot microSD
a sériové rezistory na datové sběrnici.

![DPI-1L](docs/DPI-1L_3d.png)

- Hardware: KiCad 10, projekt `DPI-1L.kicad_pro`. Projektová knihovna v `lib/`.
- Schéma PDF: [docs/DPI-1L_schema.pdf](docs/DPI-1L_schema.pdf), BOM: [docs/DPI-1L_BOM.csv](docs/DPI-1L_BOM.csv)
- Výrobní data (JLCPCB, Mouser, STEP): [production/README.md](production/README.md)
- **Souhrn a jak navázat: [docs/SOUHRN.md](docs/SOUHRN.md)**
- Návrh, mapa GPIO a pravidla pro firmware: [docs/navrh.md](docs/navrh.md)
- Které desky SAPI-1 jde na DPI-1L emulovat: [docs/emulace_desek.md](docs/emulace_desek.md)
- Podklady (pinout sběrnice, formát karty, mapa I/O): [docs/podklady.md](docs/podklady.md)
- Plná verze s buffery, emulací paměti a bus masterem: [SAPI_DPI-1](https://github.com/mlukasek/SAPI_DPI-1)

Inspirace: [MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board).

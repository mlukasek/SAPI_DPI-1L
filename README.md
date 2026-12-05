# SAPI_DPI-1L

**DPI-1L** je karta pro československý mikropočítačový systém **SAPI-1** (Tesla), která na vnitřní sběrnici ARB-1C
připojí [Raspberry Pi Pico 2 W](https://www.raspberrypi.com/products/raspberry-pi-pico-2/). Je to „light“ verze karty
[DPI-1](https://github.com/mlukasek/SAPI_DPI-1): Pico je na sběrnici přímo, bez logických obvodů. Na desce je jen
Pico, konektor sběrnice, slot microSD a pár pasivních součástek.

Pico pak počítači SAPI-1 předstírá jeho vlastní portové karty: řadič disket, diskové jednotky, IDE disk, RAM disk, sériovou kartu
s kazetou nebo hodiny. Obrazy disků má na microSD, přes Wi-Fi nabízí síť a čas z NTP.

SAPI-1 měl původně procesor 8080 (deska JPR-1), procesorové desky se Z80 (například JPR-1V) vznikly později.
DPI-1L je ověřená se Z80 na JPR-1V, s 8080 zatím ne.

<img src="docs/DPI-1L_karta.png" alt="DPI-1L" width="520">

Karta konektorem FRB dolů, render z KiCadu s doplněnými modely konektoru, tlačítka, karty microSD a odporové sítě
v patici (`python tools/render_card.py`, dělá i 3D náhledy v `docs/`). Pohled z výroby:
[docs/DPI-1L_3d.png](docs/DPI-1L_3d.png).

## Stav

| | |
|---|---|
| Hardware | **rev 1.2** (2026-11-04, vyrobená, první kus **ověřený v SAPI-1 2026-11-18**): 4 vrstvy, microSD push-push, pull-down na /RES; signálové cesty a firmware stejné jako u rev 1.1. **Rev 1.1** je vyrobená (JLCPCB), osazená a **ověřená v SAPI-1** (2026-10-14 a 15): všechny signály, RDY (WAIT), přerušení, bus master, microSD |
| Firmware | [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), společný s kartou [DPI-1](https://github.com/mlukasek/SAPI_DPI-1), verze **0.6.1** (2026-12-05, [vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases/tag/v0.6.1) s `.uf2`, tabulkou oddílů, vzorovou SD kartou a `DPI.COM` pro CP/M). Rev 1.2 nepotřebuje jiný firmware než rev 1.1. Emulace karet z obrazů na microSD (řadič disket RPD-1, PMD32-SD na DPP-1, IDE-1, sériové karty DSM-1 / DSM-1V a DSP-1 s kazetou, RAM disky ZRD-1V / ZRMD-1 a RMD-1, hodiny RTC 72421 a RTC-1, tiskárna), Repository API (Unicard) pro CP/M, Wi-Fi a síť, záloha fyzického RAM disku bus masterem, web, FTP, telnet a konzole na USB, aktualizace firmwaru po síti z webu. Podrobně v README firmwaru. |
| Síťová hra | **síťový BomberNet** ([SAPI-BomberNet](https://github.com/mlukasek/SAPI-BomberNet)) hraje na SAPI s DPI-1L proti emulátoru SAPIemu přes relay `api.mzpico.com` (2026-10-16) |
| Výrobní data | [production/](production/README.md): gerbery pro JLCPCB, BOM pro Mouser (XLSX a CSV), 3D model |

## Vlastnosti

- **Formát SAPI:** karta 150 × 140 mm do rámu SAPI-1, konektor FRB TY 517 6211, součástky THT (jen microSD je SMD).
  Od rev 1.2 čtyřvrstvá deska: vnitřní vrstvy jsou zem a napájení.
- **Pico 2 W v patici:** RP2350 (2× Cortex-M33, PIO), Wi-Fi a Bluetooth (CYW43439), USB. Anténa je nad výřezem
  u přední hrany karty.
- **Bez převodníků úrovní:** GPIO RP2350 GP0–GP25 snesou 5 V, pokud je Pico napájené, a prahy vstupů odpovídají TTL.
  Rozbor podle datasheetu je v [docs/navrh.md](docs/navrh.md).
- **Signály sběrnice na GPIO:** A0–A7, D0–D7, /IOR, /IOW, RDY (WAIT), /RES, /RTL (reset SAPI) a podle propojek
  JP1/JP2 buď přerušení (/INT0, /INTA), nebo bus master (/HOLD, /HLDA).
- **Jen I/O porty:** karta obslouží libovolný port 00h–FFh, paměť ne (nemá A8–A15, /MR, /MW).
- **microSD** na SPI1 (GP26–GP28, CS trvale na GND), od rev 1.2 slot push-push. Karta se proto po chybě přenosu nedá odpojit a srovnat,
  zotavení musí zvládnout firmware (viz [docs/SOUHRN.md](docs/SOUHRN.md), Otevřené body).
- **Napájení** ze sběrnice přes Schottkyho diodu, USB může být připojené současně (konzole, nahrávání firmwaru).
- **Měřicí lišty J3/J4** souběžně s paticí Pico pro logický analyzátor, názvy signálů na potisku.
- **Sériové rezistory na D0–D7** (RN1 8× 100 Ω v patici DIP-16), místo nich jde osadit propojky.

## Propojky

| Propojka | 1–2 (režim INT) | 2–3 (režim BM) |
|---|---|---|
| JP1 (GP19) | /INT0 → přerušení procesoru | /HOLD → žádost o sběrnici (Z80 /BUSRQ, 8080 HOLD) |
| JP2 (GP20) | /INTA ← potvrzení přerušení | /HLDA ← sběrnice uvolněna (Z80 /BUSAK, 8080 HLDA) |

Obě propojky musí být ve stejné poloze. Firmware karty emulace používá v režimu **BM**, protože software SAPI-1
přerušení portových karet nepoužívá. Na ARB-1C má být propojka JP3 v poloze AEN.

## Přiřazení GPIO

| GPIO | Signál | | GPIO | Signál |
|---|---|---|---|---|
| GP0–GP7 | D0–D7 (přes RN1) | | GP19 | /INT0 nebo /HOLD (JP1), open-drain |
| GP8–GP15 | A0–A7 | | GP20 | /INTA nebo /HLDA (JP2) |
| GP16 | /IOR | | GP21 | /RES (pull-down R2) |
| GP17 | /IOW | | GP22 | /RTL přes R1 330 Ω, open-drain |
| GP18 | RDY (WAIT), open-drain | | GP26–GP28 | microSD (SCK, MOSI, MISO) |

Čísla pinů konektoru FRB a pravidla, která musí firmware dodržet (open-drain, kdy smí budit data, vypnuté SAPI), jsou
v [docs/navrh.md](docs/navrh.md).

## Součástky

Kompletní seznam pro jednu kartu rev 1.2, včetně dílů mimo schéma (patice, lišty, propojky). Tabulku generuje
`python tools/gen_bom.py` ze schématu, stejně jako soubory pro Mouser.

<!-- BOM begin: generated by tools/gen_bom.py, do not edit -->
| Ks | Pozice | Díl | Výrobce a typ | Mouser |
|---:|---|---|---|---|
| 1 | A1 | Raspberry Pi Pico 2 WH (s kolíkovými lištami) | Raspberry Pi SC1634 (Pico 2 WH) | [358-SC1634](https://www.mouser.com/ProductDetail/358-SC1634) |
| 1 | C1 | Elektrolyt 47u/25V 5x11, rozteč 2,0 (Panasonic FC, 105 °C) | Panasonic EEU-FC1E470H | [667-EEU-FC1E470H](https://www.mouser.com/ProductDetail/667-EEU-FC1E470H) |
| 2 | C2, C3 | Keramický 100n/50V X7R, rozteč 5,08 | KEMET C322C104K5R5TA | [80-C322C104K5R](https://www.mouser.com/ProductDetail/80-C322C104K5R) |
| 1 | D1 | Schottkyho dioda 1N5817 (napájení +5 V → VSYS) | onsemi 1N5817G | [863-1N5817G](https://www.mouser.com/ProductDetail/863-1N5817G) |
| 1 | J1 | Konektor FRB 62 pin vidlice úhlová – sehnat jinde (vintage, např. ave-electro.cz) | Tesla TY 517 62 11 | – |
| 1 | J2 | Slot microSD push-push (SMD), volitelný | Hirose DM3AT-SF-PEJM5 | [798-DM3AT-SF-PEJM5](https://www.mouser.com/ProductDetail/798-DM3AT-SF-PEJM5) |
| 1 | R1 | Rezistor 330R v sérii s /RTL (nutný) | Yageo MFR-25FBF52-330R | [603-MFR-25FBF52-330R](https://www.mouser.com/ProductDetail/603-MFR-25FBF52-330R) |
| 1 | R2 | Rezistor 4k7 (pull-down /RES), volitelný | Yageo MFR-25FBF52-4K7 | [603-MFR-25FBF52-4K7](https://www.mouser.com/ProductDetail/603-MFR-25FBF52-4K7) |
| 1 | RN1 | Odporová síť 8x 100R izolovaná DIP16 (volitelné, jinak propojky) | Bourns 4116R-1-101LF | [652-4116R-1LF-100](https://www.mouser.com/ProductDetail/652-4116R-1LF-100) |
| 1 | RN2 | Odporová síť 4x 10k SIP5 (pull-upy SD), jen se SD | Bourns 4605X-101-103LF | [652-4605X-1LF-10K](https://www.mouser.com/ProductDetail/652-4605X-1LF-10K) |
| 1 | SW1 | Tlačítko pravoúhlé (RESET Pico), volitelné | Omron B3F-3150 | [653-B3F-3150](https://www.mouser.com/ProductDetail/653-B3F-3150) |
| 2 | J3, J4, JP1, JP2 | Kolíková lišta 1x40 2,54 mm, lámací (46 pinů potřeba) | Würth Elektronik 61304011121 | [710-61304011121](https://www.mouser.com/ProductDetail/710-61304011121) |
| 1 | RN1 | Patice DIP-16 300 mil (RN1, nebo propojky) | TE Connectivity 1-2199298-4 | [571-1-2199298-4](https://www.mouser.com/ProductDetail/571-1-2199298-4) |
| 2 | A1 | Dutinková lišta 1x20 2,54 mm (patice Pico) | Samtec SSW-120-01-G-S | [200-SSW12001GS](https://www.mouser.com/ProductDetail/200-SSW12001GS) |
| 2 | JP1, JP2 | Zkratovací propojka (jumper) 2,54 mm, volba režimu INT/BM | Samtec SNT-100-BK-T | [200-SNT100BKT](https://www.mouser.com/ProductDetail/200-SNT100BKT) |
<!-- BOM end -->

**Nákup u Mouseru:** soubor [production/DPI-1L_BOM_Mouser.xlsx](production/DPI-1L_BOM_Mouser.xlsx) (nebo
[CSV](production/DPI-1L_BOM_Mouser.csv)) nahrajte do [Mouser BOM Tool](https://www.mouser.com/bom/) (po přihlášení k účtu Mouser). Záhlaví sloupců
odpovídají šabloně Mouseru, BOM Tool je přiřadí sám. Množství je na jednu kartu, pro více karet ho v BOM Tool
vynásobte. Ověřeno 2026-11-30: BOM Tool našel všechny díly kromě konektoru FRB a jeho cena sedí s cenou níže.
Mouser posílá zdarma většinu objednávek nad 1 800 Kč.

- **Konektor FRB TY 517 6211/62** Mouser nemá, mají ho místní prodejci. Varianta 6241 nesedí, má matici M2,5.
- **Volitelné díly:** J2, RN2 a C3 (microSD), SW1 (RESET Pico), J3/J4 (měřicí lišty), RN1 (místo něj propojky
  v patici), R2 (pull-down /RES). R1 330 Ω je nutný: omezuje vybíjecí proud kondenzátoru 20 µF na /RTL desky JPR-1V.
- **Cena** u Mouseru (cz.mouser.com, 2026-11-30) asi 680 Kč za kartu bez DPH a dopravy, z toho Pico 2 WH 176 Kč.
  Všechny díly byly skladem.
- Rev 1.1 měla slot microSD Molex 104031-0811 a neměla R2.

## Výroba a oživení

1. Desky: [production/README.md](production/README.md) (zip gerberů pro JLCPCB, parametry objednávky). Od rev 1.2
   čtyřvrstvá FR-4 1,6 mm, HASL bez olova nebo ENIG.
2. Součástky podle oddílu [Součástky](#součástky) (XLSX pro Mouser). Osazení ručně, microSD jako první. Pico
   zatím mimo patici.
3. Bez Pico zkontrolovat zkraty +5 V a +3,3 V proti GND.
4. Pico jen na USB a mimo SAPI: z [posledního vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases/latest) nahrát napřed tabulku oddílů a pak firmware.
   Podržet BOOTSEL, připojit USB a na disk `RP2350` přetáhnout `SAPI_DPI_partitions.uf2`; disk zůstane připojený, na
   něj pak přetáhnout `SAPI_DPI-1L_v….uf2`. Ověřit USB konzoli (`status`). Další verze firmwaru se nahrávají po síti
   z webu DPI (Update firmware). Na microSD (FAT32 nebo exFAT) zkopírovat obsah `DPI_SD_DEMO-….zip` z téhož
   vydání. Wi-Fi: v konzoli na USB `wifi add` (návod v `README.TXT` na kartě).
5. Do SAPI (vypnutého) zasunout s propojkami v BM. Firmware sběrnici nejdřív jen poslouchá, příkaz konzole `bus pins`
   (po `expert`) ukáže stav signálů, `status` přehled DPI a SAPI.

Postup oživení první desky a co se při něm měřilo: [docs/SOUHRN.md](docs/SOUHRN.md), měření v repu firmwaru
(`docs/mereni.md`, `docs/casovani.md`).

## Struktura repozitáře

| Soubor / složka | Obsah |
|---|---|
| `DPI-1L.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | projekt v KiCadu 10 (zdroj pravdy) |
| `lib/` | projektová knihovna: konektor sběrnice SAPI, footprint FRB TY 517 6211 |
| `production/` | výrobní data rev 1.2, BOM pro Mouser (XLSX a CSV), 3D model STEP |
| `docs/` | schéma v PDF, BOM, obrázky, návrh a rozhodnutí, rešerše |
| `tools/` | skripty: schéma a BOM (aktuální), deska rev 1.0/1.1 a routování, přechod na rev 1.2 (`rev12_pcb.py`) |

### Dokumentace

- [docs/SOUHRN.md](docs/SOUHRN.md): stav, hlavní rozhodnutí, otevřené body, postup oživení.
- [docs/navrh.md](docs/navrh.md): návrh, rozbor 5V tolerance, mapa GPIO, pravidla pro firmware, reset SAPI.
- [docs/emulace_desek.md](docs/emulace_desek.md): které desky SAPI-1 jde na DPI-1L emulovat.
- [docs/podklady.md](docs/podklady.md): pinout sběrnice, formát karty, mapa I/O.
- [docs/DPI-1L_schema.pdf](docs/DPI-1L_schema.pdf): schéma.

## Úpravy návrhu

Deska se upravuje ručně v KiCadu 10. Schéma generuje `python tools/gen_sch.py` (drží se aktuální). Skripty
`gen_pcb.py` a `build_pcb.sh` vytvořily dvouvrstvou desku rev 1.0/1.1 a **přepíšou ruční změny**, na hlavní soubory
projektu je nespouštějte. Rev 1.2 vznikla skriptem `rev12_pcb.py` z rev 1.1 ([tools/README.md](tools/README.md)).
BOM pro Mouser: `python tools/gen_bom.py` (z polí Manufacturer, MPN a Mouser ve schématu) zapíše CSV, XLSX
a tabulku v tomto README. Gerbery a STEP:
příkazy `kicad-cli` v [production/README.md](production/README.md).

## Plány

- **DPI-1**, plná verze s buffery, emulací paměti a plným bus masterem:
  [SAPI_DPI-1](https://github.com/mlukasek/SAPI_DPI-1).
- Hardware DPI-1L je hotový (rev 1.2). Další vývoj je ve firmwaru: [plán](https://github.com/mlukasek/SAPI_DPI-firmware/blob/main/docs/plan.md).

## Licence a poděkování

Hardware je pod licencí **GNU GPL v3** ([LICENSE](LICENSE)), stejně jako firmware.

Inspirace: [MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board) (Pico přímo na sběrnici
Sharp MZ-800). Podklady o SAPI-1: [sapi.cz](https://sapi.cz), katalog TESLA (konektor FRB).

Autor: Martin Lukášek ([8bity.cz](https://8bity.cz)).

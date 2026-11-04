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

Karta konektorem FRB dolů, render z KiCadu s doplněnými modely konektoru, slotu microSD a tlačítka
(`python tools/render_card.py`). Pohled z výroby: [docs/DPI-1L_3d.png](docs/DPI-1L_3d.png).

## Stav

| | |
|---|---|
| Hardware | **rev 1.2** (2026-11-04, navržená, zatím nevyrobená): 4 vrstvy, microSD push-push, pull-down na /RES; signálové cesty a firmware stejné jako u rev 1.1. **Rev 1.1** je vyrobená (JLCPCB), osazená a **ověřená v SAPI-1** (2026-10-14 a 15): všechny signály, RDY (WAIT), přerušení, bus master, microSD |
| Firmware | [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware), verze 0.4.0 (2026-10-20), společný s kartou [DPI-1](https://github.com/mlukasek/SAPI_DPI-1): Repository API (Unicard), Wi-Fi, síť, emulace karet RPD-1 (8" diskety), DPP-1 + PMD32-SD, IDE-1, DSM-1, DSP-1, ZRD-1V / ZRMD-1, RMD-1 / RMD-1Z, hodiny RTC 72421 a RTC-1; tiskárna LST: do souborů a na síť; web a telnet, správce souborů na SD, RAM disk do PC a zpět jako Intel HEX (i fyzická ZRD-1V přes bus master). Verze 0.3.0 (2026-10-18) přidala hlavně kartu DPI-1. Pro DPI-1L z ní plyne bus master ZRD-1V po 512 B (znaky z terminálu se při záloze neztrácí), opakování zálohy při dlouhém WAIT a `bus poke` až 64 bajtů. Na DPI-1L je 0.3.0 ověřená v SAPI 2026-10-18 v noci (regrese ve firmwaru `docs/mereni.md`). Nově `bench check`: DPI ověří, že fyzické karty z `[bench]` v rámu opravdu jsou (na webu fajfky pod kartami; DPI-1L I/O karty, DPI-1 i paměťové). 2026-10-19: PMD32-SD v přerušení časovače (žádné „R/W err!“, když DPI zároveň pracuje se SD), RAM podle zapnutých karet (halda 32 KB, zbytek pool), `card add/remove` i na webu, dva kusy DPP-1, IDE-1, DSM-1 a RAM disků, studený start (Z80 čeká ve WAIT, dokud DPI nenaběhne, pak reset SAPI). Na DPI-1L zatím jen přeložené, ověřeno na DPI-1. Jen na DPI-1 (bus master do paměti): FDC-1 a MFC-1A s DMA a menu ECMONu po zapnutí. 2026-10-20: MCP server pro Claude Code, oprava zámku mezi jádry, RAM disk zapisuje na SD z kopie a nejpozději 4 s po změně (na DPI-1L přeloženo); jen DPI-1: `bench test` (skutečný test karet v rámu, ověřený na všech kartách), paměť SAPI na webu a obraz AND-1V a CGA-1V jako PNG. Pro obě: cache RAM disku vyhazuje napřed nezměněné bloky. Večer: web česky i anglicky (podle prohlížeče nebo tlačítkem CZ / EN, pro obě karty); jen DPI-1: lehký debugger (zastavení přes NMI, registry, body přerušení, kroky). Emulovaná RMD-1 ověřená se systémy ZPS-4 (CP/M R. Peřiny z RPD-1 a FDC-1, ELIS; na DPI-1). **Regrese na DPI-1L 2026-10-20 večer prošla** (data přes všechny disky, PMD32-SD v souběhu, RPD-1, RMD-1, DSP-1, tiskárna, resety, studený start). |
| Síťová hra | **síťový BomberNet** ([SAPI-BomberNet](https://github.com/mlukasek/SAPI-BomberNet)) hraje na SAPI s DPI-1L proti emulátoru SAPIemu přes relay `api.mzpico.com` (2026-10-16) |
| Výrobní data | [production/](production/README.md): gerbery pro JLCPCB, BOM pro Mouser, 3D model |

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
| GP16 | /IOR | | GP21 | /RES |
| GP17 | /IOW | | GP22 | /RTL přes R1 330 Ω, open-drain |
| GP18 | RDY (WAIT), open-drain | | GP26–GP28 | microSD (SCK, MOSI, MISO) |

Čísla pinů konektoru FRB a pravidla, která musí firmware dodržet (open-drain, kdy smí budit data, vypnuté SAPI), jsou
v [docs/navrh.md](docs/navrh.md).

## Součástky

| Ozn. | Součástka | Poznámka |
|---|---|---|
| A1 | Raspberry Pi Pico 2 W (SC1634, s lištami) | v patici ze dvou dutinkových lišt 1×20 |
| J1 | konektor FRB **TY 517 6211/62** | ne varianta 6241 (má matici M2,5); Mouser ho nemá, mají ho místní prodejci |
| J2 | microSD Molex 104031-0811 | jediný SMD díl |
| D1 | 1N5817 | napájení +5 V → VSYS |
| C1, C2, C3 | 47 µF/25 V, 2× 100 nF | |
| R1 | 330 Ω | v sérii s /RTL, nutný (vybíjení 20 µF na JPR-1V) |
| RN1 | 8× 100 Ω, DIP-16 v patici | sériové rezistory D0–D7, volitelné |
| RN2 | 10 kΩ, SIP5 | |
| SW1 | tlačítko RESET Pico | volitelné |
| J3, J4, JP1, JP2 | lámací lišta 1×40 + 2 zkratovací propojky | měřicí lišty, propojky režimu |

Úplný BOM s čísly Mouser: [docs/DPI-1L_BOM.csv](docs/DPI-1L_BOM.csv),
[production/DPI-1L_BOM_Mouser.csv](production/DPI-1L_BOM_Mouser.csv) (i díly mimo schéma: patice, lišty).

## Výroba a oživení

1. Desky: [production/README.md](production/README.md) (zip gerberů pro JLCPCB, parametry objednávky). Od rev 1.2
   čtyřvrstvá FR-4 1,6 mm, HASL bez olova nebo ENIG.
2. Osazení ručně, microSD jako první. Pico zatím mimo patici.
3. Bez Pico zkontrolovat zkraty +5 V a +3,3 V proti GND.
4. Pico jen na USB a mimo SAPI: nahrát firmware, ověřit LED a USB konzoli.
5. Do SAPI (vypnutého) zasunout s propojkami v BM. Firmware sběrnici nejdřív jen poslouchá, příkaz konzole `bus pins`
   (po `expert`) ukáže stav signálů, `status` přehled DPI a SAPI.

Postup oživení první desky a co se při něm měřilo: [docs/SOUHRN.md](docs/SOUHRN.md), měření v repu firmwaru
(`docs/mereni.md`, `docs/casovani.md`).

## Struktura repozitáře

| Soubor / složka | Obsah |
|---|---|
| `DPI-1L.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | projekt v KiCadu 10 (zdroj pravdy) |
| `lib/` | projektová knihovna: konektor sběrnice SAPI, footprint FRB TY 517 6211 |
| `production/` | výrobní data (zatím rev 1.1), BOM pro Mouser (rev 1.2), 3D model STEP |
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
BOM pro Mouser: `python tools/gen_bom.py` (z polí Manufacturer, MPN a Mouser ve schématu). Gerbery a STEP:
příkazy `kicad-cli` v [production/README.md](production/README.md).

## Plány

- **DPI-1**, plná verze s buffery, emulací paměti a plným bus masterem:
  [SAPI_DPI-1](https://github.com/mlukasek/SAPI_DPI-1).
- Hardware DPI-1L je hotový. Další vývoj je ve firmwaru (spolehlivost SD karty, další karty, webové rozhraní).

## Licence a poděkování

Hardware je pod licencí **GNU GPL v3** ([LICENSE](LICENSE)), stejně jako firmware.

Inspirace: [MZPico-800-Frugal-Board](https://github.com/MZPico/MZPico-800-Frugal-Board) (Pico přímo na sběrnici
Sharp MZ-800). Podklady o SAPI-1: [sapi.cz](https://sapi.cz), katalog TESLA (konektor FRB).

Autor: Martin Lukášek ([8bity.cz](https://8bity.cz)).

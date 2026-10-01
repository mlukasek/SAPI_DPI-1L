# DPI-1L – návrh hardware (light verze DPI-1)

Stav: návrh, 2026-10-01. Plná verze: `..\SAPI_DPI-1` (https://github.com/mlukasek/SAPI_DPI-1).
Podklady (pinout sběrnice, formát karty, mapa I/O): [podklady.md](podklady.md).

## Cíl

Co nejjednodušší karta pro SAPI-1 s **Raspberry Pi Pico 2 W**. Přístup **jen na I/O porty** a bez logických
obvodů, podobně jako MZPico-800-Frugal-Board. Zachovat Pico 2 W, rozložení SD karty a co nejvíc z DPI-1, aby šel
sdílet firmware.

## Rozhodnutí (odsouhlaseno s autorem 2026-10-01)

| Téma | Rozhodnutí |
|---|---|
| Modul | Raspberry Pi Pico 2 W (RP2350A + CYW43439) v patici (2× dutinková lišta 1×20) |
| Formát | Plný **150 × 140 mm**, jako DPI-1 (sedí ve vodítkách). Anténa k přední hraně nad výřezem v DPS. |
| Sběrnice | A0–A7, D0–D7, /IOR, /IOW, RDY, /INT0, /INTA, /RES, /RTL. Všechno **přímo na GPIO**, bez bufferů. |
| Napájení | +5 V sběrnice → **1N5817** → VSYS, kondenzátor. USB a sběrnici lze připojit současně. |
| Volitelné | Slot microSD (SMD, jako DPI-1), tlačítko RUN (reset Pico), **sériové rezistory na D0–D7** |
| Bez | bus master, emulace paměti, MAP1/2, /INT1 (NMI), /M1, stavový registr, latche, OLED, UART |

## Proč to jde bez převodníků úrovní

- **RP2350 má GPIO 5V tolerantní** (fault tolerant), **pokud je napájené IOVDD = 3,3 V**. Neplatí to pro ADC piny
  GP26–GP29. RP2040 (Frugal) tohle oficiálně nemá, proto tam je varování „use at your own risk“.
- Pico je napájené ze sběrnice, takže při zapnutém SAPI je IOVDD vždy přítomné. Výjimkou je náběh zdroje
  (krátké okno, kdy +5 V roste dřív než 3V3 z měniče Pico). Proudy jsou omezené pull-upy 10k na backplane.
- Pico budí sběrnici 3,3 V. To pro TTL vstupy (VIH 2,0 V) stačí.
- Vstupní prahy Pico proti TTL výstupům (VOH LS ≥ 2,7 V) mají menší, ale dostatečnou rezervu. Ověřit
  v datasheetu RP2350 (VIH při IOVDD 3,3 V).

## Přiřazení GPIO (Pico 2 W)

5V tolerantních GPIO je **23** (GP0–GP22) a vyjdou přesně. GP23–25 a GP29 obsadil CYW43. GP26–28 nejsou 5V tolerantní, a proto slouží
SD kartě (3,3 V).

| GPIO | Signál | Pin FRB | Směr | Pozn. |
|---|---|---|---|---|
| GP0–GP7 | D0–D7 | 37, 38, 35, 32, 31, 34, 33, 36 | BD | volitelně přes sériové rezistory RN1 (100 Ω) |
| GP8–GP15 | A0–A7 | 40, 39, 42, 41, 44, 43, 46, 45 | IN | |
| GP16 | /IOR | 10 | IN | pull-up 10k je na backplane |
| GP17 | /IOW | 12 | IN | pull-up 10k je na backplane |
| GP18 | RDY | 3 | OD | L = WAIT. Pull-up 1k na JPR-1V (→ ~5 mA). **Stejný GPIO jako DPI-1.** |
| GP19 | /INT0 | 62 | OD | → Z80 /INT |
| GP20 | /INTA | 61 | IN | potvrzení přerušení. Pico může dodat vektor (IM2) |
| GP21 | /RES | 8 | IN | reset systému. Zároveň indikuje vypnuté SAPI (viz pravidla) |
| GP22 | /RTL | 1 | OD | reset SAPI (jako tlačítko) |
| GP26 | SD_SCK | – | | SPI1. **Shodné s DPI-1 a MZPico.** |
| GP27 | SD_MOSI | – | | SPI1 TX (CMD) |
| GP28 | SD_MISO | – | | SPI1 RX (DAT0). CS (DAT3) trvale na GND |
| RUN | ~RUN | – | | tlačítko SW1 na GND (volitelné) |
| VSYS | VSYS | 15–18 | | +5 V přes 1N5817 |

OD = open-drain emulovaný v Pico: výstupní hodnota trvale 0, přepíná se jen směr (pindir).

Výhoda pro PIO: `in pins, 18` od IN_BASE = 0 sejme jedním čtením data, adresu, /IOR a /IOW.
Na RP2350 lze pro `mov x, pins` maskovat počet pinů (IN_COUNT).

Na desce nejsou vlastní LED ani tlačítko. Jako uživatelská LED slouží LED na Pico (CYW43 WL_GPIO0) a jako uživatelské
tlačítko BOOTSEL. Firmware ho umí číst přes QSPI CS (viz pico-examples `picoboard/button`).

## Kompatibilita s DPI-1

| Úroveň | Kompatibilní? |
|---|---|
| Modul, napájení, microSD (GP26–28, CS na GND) | ano |
| RDY na GP18 | ano |
| Data na GP0–GP7 | ano. Na DPI-1 jde o sdílenou sběrnici PB, kudy v datové fázi tečou data. |
| Adresa, stroby, /INTA, řízení | ne. DPI-1 multiplexuje adresu přes PB a /INT0 a /RTL ovládá přes latch. |
| PIO programy sběrnice | ne. Každá deska má svoje, typ desky se volí při překladu (`DPI_BOARD=DPI1` / `DPI1L`). |
| WiFi, USB, SD, web, konfigurace | ano, společný kód |
| **Portové rozhraní viditelné ze Z80** | **ano, navrhnout společně.** Software v SAPI pak běží na obou deskách. |

### Co DPI-1L umí a co ne

- **Umí:** libovolné I/O porty 00h–FFh (dekód v softwaru), WAIT, přerušení /INT0 s vektorem IM2,
  reset SAPI, detekci resetu. Dále WiFi, USB a microSD. Příklady emulací portových karet:
  - DSM-1/DTR-1 (10h–13h) jako terminál přes WiFi (telnet/web),
  - ZRD-1V ramdisk (60h–63h),
  - RTC (70h–7Fh) s časem z NTP,
  - IDE-1/PMD 32-SD (58h–5Fh) se SD kartou nebo cloudem,
  - vlastní „mailbox“ porty pro přenos souborů.
- **Neumí:** emulaci paměti (ROM/RAM), bus master (nahrání do RAM bez spolupráce Z80), MAP1/2, NMI, trace /M1.
  Nahrání programu do SAPI proto vyžaduje zavaděč na straně Z80, který čte data z portu.

## Pravidla pro firmware (bez obvodů nutná)

1. **SAPI vypnuté, Pico na USB:** sběrnice je bez napětí, takže /IOR a /IOW se čtou jako L (aktivní).
   Firmware **nesmí budit D0–D7**, dokud je /RES = L, ani když jsou /IOR a /IOW aktivní současně.
   Jinak by napájel nenapájené SAPI přes ochranné diody vstupů. /RES = L současně znamená „SAPI v resetu nebo vypnuté“.
2. **Open-drain výstupy RDY, /INT0 a /RTL:** OUT = 0 trvale, ovládat jen směr. **Nikdy nebudit H**, bojovalo by to
   s dalšími OC výstupy na sběrnici.
3. **D0–D7 budit jen během vlastního /IOR** (nebo /INTA při dodání vektoru). Po náběžné hraně /IOR co nejdřív
   do Z. Použít INPUT_SYNC_BYPASS na vstupech sběrnice (jinak přidává 2 takty zpoždění).
4. Na pinech sběrnice **nezapínat vnitřní pull-upy** (pin je tažen na 5 V). Pull-down na GP0–7 také ne
   (RP2350-E9).
5. Síla výstupu 8–12 mA (RDY: pull-up 1k na JPR → ~5 mA). Slew rate pomalý, menší zvonění.
6. Po resetu má Pico všechny piny jako vstupy. Nenaprogramované Pico je pro sběrnici **pasivní** (na rozdíl od
   DTR-1, které drželo RDY v L až do inicializace).
7. Časování: T = 500 ns při 2 MHz, 250 ns při TURBO 4 MHz. PIO buď dekóduje okno portů samo
   (porovnání A[7:n] s Y), nebo vloží RDY ke každému /IOR a /IOW a rozhodnutí nechá na jádru
   (zpomalí všechny I/O cykly systému). Rozhodne se ve firmwaru.

## Sériové rezistory D0–D7 (volitelné)

- **RN1 = 8× 100 Ω izolovaná síť v DIP16** (např. Bourns 4116R-1-101), DIL v SAPI stylu.
- Omezí proud při kolizi na sběrnici (chyba firmwaru, dvě karty na stejném portu) a tlumí zvonění 3,3V hran.
- Úbytek: zátěž D na sběrnici je řádově jednotky mA v úrovni L (LS vstupy), na 100 Ω to dělá desetiny voltu.
  Větší hodnotu (220 Ω) nepoužívat, pokud je na sběrnici hodně karet.
- Kdo rezistory nechce, osadí místo RN1 paticí DIP16 s drátovými propojkami nebo zkratuje pady (varianta „žádné obvody“).

## Napájení

- +5 V ze sběrnice (piny 15–18), GND (19, 20, 53, 54). ±12 V, −5 V ani S3–S6 se nepoužívají.
- D1 1N5817: +5 V → VSYS. Na Pico je interní Schottky z VBUS, takže USB a sběrnice tvoří diodové OR.
- C1 elektrolyt 10–47 µF + C2 100 nF na +5 V u konektoru.
- Odběr: Pico 2 W s WiFi špičkově ~300 mA, SD karta ~100 mA.

## Mechanika

- Karta 150 × 140 mm, 2 vrstvy, konektor FRB TY 517 6211 (rozteč 2,5 mm), klíč C6. Footprint a symbol
  převzít z `..\SAPI_DPI-1\lib` (SAPI_Bus_62, FRB_TY5176211_SAPI, keepout kolem děr M1,6).
- Pico v patici u přední hrany jako na DPI-1, anténa nad výřezem v DPS. Pod anténou ani kolem ní není měď.
- Výška ≤ 15 mm (rozteč slotů 20 mm). Pico v patici má ~13–14 mm.
- Vedení D0–D7 a A0–A7 od konektoru k Pico držet krátké. Pico proto umístit blíž ke konektoru než na DPI-1? Rozhodnout
  při rozmístění. Anténa ale musí zůstat u přední hrany.

## Otevřené body

- [ ] Ověřit pull-upy /INT0 a /RTL na JPR-1V (jinak přidat pull-up na kartu, ale na 3,3 V ne, jedině na +5 V).
- [ ] Ověřit v datasheetu RP2350: VIH při IOVDD 3,3 V a chování pull-upů na 5V tolerantním padu.
- [ ] Rozmístění: Pico u přední hrany (anténa) vs. krátké vedení sběrnice.
- [ ] Společné portové rozhraní DPI-1 / DPI-1L (adresa, např. okno v 80h–BFh, konfigurovatelné).
- [ ] Měřicí lišta pro logický analyzátor (jako J3/J4 na DPI-1)? Zatím ne, vše je přímo na pinech Pico.

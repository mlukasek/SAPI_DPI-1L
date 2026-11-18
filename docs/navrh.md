# DPI-1L – návrh hardware (light verze DPI-1)

Stav: navrženo 2026-10-01 (rev 1.1 2026-10-02, rev 1.2 2026-11-04), rev 1.1 vyrobená a ověřená v SAPI 2026-10-15,
rev 1.2 vyrobená a první kus ověřený v SAPI 2026-11-18 (oddíl Rev 1.2). Plná verze: `..\SAPI_DPI-1` (https://github.com/mlukasek/SAPI_DPI-1).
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
| Sběrnice | A0–A7, D0–D7, /IOR, /IOW, RDY, /RES, /RTL a podle propojek JP1/JP2 buď /INT0 + /INTA (režim INT), nebo /HOLD + /HLDA (režim BM, rev 1.1). Všechno **přímo na GPIO**, bez bufferů. |
| Napájení | +5 V sběrnice → **1N5817** → VSYS, kondenzátor. USB a sběrnici lze připojit současně. |
| Volitelné | Slot microSD (SMD, od rev 1.2 push-push), tlačítko RUN (reset Pico), pull-down /RES (R2, rev 1.2), **sériové rezistory na D0–D7**, měřicí lišty J3/J4 pro logický analyzátor (doplněno 2026-10-01) |
| Nutné | **R1 330 Ω v sérii s /RTL** (omezí proud do GPIO při vybíjení 20 µF na JPR-1V, viz níže) |
| Bez | plný bus master (A8–A15, /MR, /MW), emulace paměti, MAP1/2, /INT1 (NMI), /M1, stavový registr, latche, OLED, UART |
| Rev 1.1 (2026-10-02) | **Částečný bus master** jen pro I/O cykly: přes /HOLD a /HLDA zastavit CPU a přistupovat na portové karty (např. číst a zapisovat obsah RAM disku ZRMD-1). Volí se propojkami JP1/JP2 místo /INT0 a /INTA. /RTL zůstává. |
| Rev 1.2 (2026-11-04) | **4 vrstvy** (In1 GND, In2 +5V / +3V3), **microSD push-push** Hirose DM3AT-SF-PEJM5, **pull-down 4k7 na /RES** (R2, volitelný). Signálové cesty z rev 1.1 beze změny, firmware beze změny. |

## Proč to jde bez převodníků úrovní (ověřeno v datasheetu RP2350)

Zdroj: RP2350 Datasheet (https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf), kap. 14.8.2 (typy pinů),
14.9.1 (absolutní maxima), 14.9.4 (Table 1436), 9.6 a 9.7 (pady, izolační latche), errata E9.

| Parametr | Hodnota | Pozn. |
|---|---|---|
| Typ pinů GP0–GP25 | **Digital IO (FT)**, fault tolerant | „tolerate voltages up to 5.5 V, provided IOVDD is powered to 3.3 V“ |
| Typ pinů GP26–GP29 | Digital IO / Analogue | **nejsou FT**, max. IOVDD + 0,5 V. Proto je na nich SD karta (3,3 V). |
| VPIN_FT, IOVDD = 3,3 V | −0,5 … **5,5 V** | IOVDD musí být přítomné |
| VPIN_FT, IOVDD = 0 V | −0,5 … **3,63 V** | nenapájené Pico 5 V nesnese |
| VIH / VIL (IOVDD 3,3 V) | **2,0 V** / **0,8 V** | přesně prahy TTL |
| Hystereze (Schmitt) | ≥ 0,2 V | Schmitt je po resetu zapnutý, nechat ho |
| VOH / VOL | ≥ 2,62 V / ≤ 0,5 V | při zatížení 2/4/8/12 mA podle nastavení |
| Součet proudu do GND (IIOVSS_MAX) | 100 mA | všechny GPIO dohromady |
| Stav po resetu | vstup **vypnutý** (IE = 0), pull-down | výstupy nebudí nic |

- **Rezervy TTL:**
  - LS výstup H ≥ 2,7 V proti VIH 2,0 V dává rezervu 0,7 V.
  - LS výstup L ≤ 0,5 V proti VIL 0,8 V dává 0,3 V.
  - Pico budí 3,3 V proti TTL VIH 2,0 V.
  - Na sběrnici jsou jen TTL vstupy (vstupní proud jednotky mA v L), takže stačí síla výstupu 8 mA.
- **Náběh napájení:** nenapájený FT pin snese jen 3,63 V. Pico je napájené ze sběrnice a měnič Pico (buck-boost)
  dává 3,3 V už od VSYS ~1,8 V. Během náběhu sběrnice je CPU v resetu (MCP100 drží /RES ~350 ms) a strobe jsou
  v H jen s úrovní +5 V, která teprve roste. Riziko je malé a proudy omezují pull-upy 10k.
- **Erratum RP2350-E9** (zvýšený svod vstupu v neurčité oblasti, pull-down nefunguje) se týká jen steppingu **A2**,
  A3 a A4 ho mají opravené. Na pinech sběrnice (buzených TTL) by stejně nevadilo. Starší Pico 2 může mít A2, firmware
  může stepping zjistit z CHIP_ID.REVISION.
- **Izolační latche padů (RP2350):** po resetu jsou piny izolované, dokud firmware nevynuluje bit ISO. SDK to dělá
  v `gpio_set_function()`. Nenaprogramované nebo bootující Pico je vůči sběrnici pasivní.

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
| GP19 | /INT0 **nebo** /HOLD (JP1) | 62 / 2 | OD | /INT0 → Z80 /INT, /HOLD → Z80 /BUSRQ. Pull-up 1k na JPR-1V (R8) mají oba. |
| GP20 | /INTA **nebo** /HLDA (JP2) | 61 / 5 | IN | /INTA = potvrzení přerušení (= /IORQ + /M1 na JPR-1V), Pico může dodat vektor (IM2). /HLDA = Z80 /BUSAK (74LS125 na JPR-1V). |
| GP21 | /RES | 8 | IN | reset systému (= /CLR z JPR-1V, buzený LS125). Zároveň indikuje vypnuté SAPI (viz pravidla). |
| GP22 | /RTL | 1 | OD | žádost o reset SAPI (jako tlačítko), **přes R1 330 Ω** |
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

Podrobný seznam všech desek SAPI-1 (kategorie A/B/C, porty, jak emulovat): [emulace_desek.md](emulace_desek.md).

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
   **Změřeno 2026-10-15: při vypnutém SAPI čte /RES 1** (74LS125 na JPR-1V bez napájení, vstup plave, na RP2350 A2
   kvůli erratu E9 1). Spolehlivé je /IOR a /IOW současně v L. Firmware proto bere „SAPI běží“ jako /RES = 1
   **a** ne obě /IOR a /IOW v L (`dpi_bus_sapi_running()` ve firmwaru).
2. **Open-drain výstupy RDY, /INT0, /HOLD a /RTL:** OUT = 0 trvale, ovládat jen směr. **Nikdy nebudit H**, bojovalo by to
   s dalšími OC výstupy na sběrnici.
3. **D0–D7 budit jen během vlastního /IOR** (nebo /INTA při dodání vektoru). Po náběžné hraně /IOR co nejdřív
   do Z. Použít INPUT_SYNC_BYPASS na vstupech sběrnice (jinak přidává 2 takty zpoždění).
4. Na pinech sběrnice **nezapínat vnitřní pull-upy ani pull-downy**. Sběrnici budí TTL a vnitřní odpory jsou zbytečná
   zátěž. Schmitt nechat zapnutý.
5. Síla výstupu 8 mA pro D0–D7, 12 mA pro RDY a /INT0 (pull-up 1k na JPR-1V, tedy ~5 mA). Slew rate pomalý, menší zvonění.
   Součet proudů do GND všech GPIO max. 100 mA (IIOVSS_MAX).
6. Po resetu má Pico všechny piny jako vstupy (IE = 0, izolované). Nenaprogramované Pico je pro sběrnici **pasivní** (na rozdíl od
   DTR-1, které drželo RDY v L až do inicializace).
7. Časování: T = 500 ns při 2 MHz, 250 ns při TURBO 4 MHz. PIO buď dekóduje okno portů samo
   (porovnání A[7:n] s Y), nebo vloží RDY ke každému /IOR a /IOW a rozhodnutí nechá na jádru
   (zpomalí všechny I/O cykly systému). Rozhodne se ve firmwaru.

8. **/RES při resetu z /RTL je krátký pulz** (jednotky µs, viz níže). Zachytávat ho hranou (PIO nebo GPIO IRQ),
   ne dotazováním. Po zapnutí drží /RES = L supervisor MCP100 ~350 ms.
9. **Reset SAPI přes /RTL:** nejdřív uvolnit RDY (a /INT0). Reset se provede až v nejbližším cyklu /M1, takže při
   trvalém WAIT by nenastal. /RTL držet v L **≥ 100 ms** (kondenzátor 20 µF na JPR-1V se vybíjí přes R1, viz níže),
   pak uvolnit. Pulz /RES přijde už během držení /RTL, ne až po uvolnění.

## Reset na JPR-1V: /RTL a /RES (podle schématu JPR-1V rev 1.1, list 1 a 2)

- **/RTL (pin 1)** je vstup žádosti o reset, tedy tlačítko nebo OC k zemi. Na JPR-1V je zapojení
  R13 100 Ω → uzel s R14 10k na +5 V a **CC 20 µF na GND** → 74LS14 → D a /R klopného obvodu 74LS74 (IC24A), hodiny = **/M1**.
  - Q spouští monostabilní klopný obvod 74LS123 (IC16A, R10 15k, CA 1 nF), který dává pulz jednotky µs.
  - Jeho /Q jde spolu s /RST supervisoru MCP100-475 (IC13) přes 74LS10 a 74LS14 na **/CLR**, tedy na reset Z80 a reset portů.
- **/RES (pin 8)** = /CLR přes 74LS125 (IC22D, trvale povolený). Je to tedy **informace, že systém je v resetu**:
  - po zapnutí ~350 ms (MCP100),
  - po /RTL krátký pulz synchronizovaný s /M1,
  - při vypnutém SAPI 0 V.
- **Proč R1 330 Ω:**
  - Bez rezistoru by GPIO při stažení /RTL vybíjel 20 µF nabitý na 5 V jen přes R13 100 Ω, tedy špičkou ~35 mA
    po dobu jednotek ms. To je mimo rozsah výstupu (max. 12 mA).
  - S R1 330 Ω je špička ~10 mA a ustálená úroveň uzlu 5 V × 470 / 10 470 ≈ 0,22 V. To je bezpečně pod prahem 74LS14
    (VT− ≥ 0,6 V).
  - Vybití na 0,6 V trvá ~20 ms (τ ≈ 20 µF × 470 Ω), odtud ≥ 100 ms držení s rezervou.
  - DTR-1 řešilo totéž tranzistorem BS170.
- **Pull-upy na JPR-1V (R8 1k):** /INT0, /INT1, RDY a /HOLD. Na kartě proto žádné pull-upy nejsou.
- **Datová sběrnice JPR-1V:** 74LS245, DIR k CPU při /MR, /IOR a /INTA. Karta tedy smí budit D0–D7 během svého
  /IOR a při /INTA (vektor IM2).

## Rev 1.1: režim INT / BM (částečný bus master)

Propojky JP1 (GP19) a JP2 (GP20), lišty 1×3 se zkratovací propojkou. **Obě musí být ve stejné poloze** a stejný režim
musí být nastavený i ve firmwaru, protože firmware polohu propojek nepozná.

| Poloha | JP1 (GP19) | JP2 (GP20) | Režim |
|---|---|---|---|
| 1–2 (INT, nahoře) | /INT0 (pin 62) | /INTA (pin 61) | přerušení pro emulované karty, vektor IM2 |
| 2–3 (BM, dole) | /HOLD (pin 2) | /HLDA (pin 5) | částečný bus master pro I/O cykly |

/INTA podle rešerše žádná emulovatelná karta nepotřebuje (viz `emulace_desek.md`). /INT0 používají hlavně sériové karty
a RTC, řada ovladačů se ale na stav jen dotazuje. /RTL zůstává vždy, protože je to jediný skutečný reset (doplňuje bus master: po
nahrání dat do RAM disku lze SAPI resetovat).

### Proč stačí /HOLD a /HLDA

Při /HLDA = L je JPR-1V odpojená:
- /IOR, /IOW, /MR a /MW jsou v Z a drží je pull-upy 10k na backplane.
- Datový buffer 74LS245 je vypnutý.
- Adresní buffery 8282 na ARB-1C se odpojí přes /AEN. **JP3 na ARB-1C musí být v poloze 2–3**, což je standard a stejný požadavek jako u DPI-1.

Pico pak budí A0–A7, D0–D7, /IOR a /IOW samo. A8–A15 plavou a /MR a /MW zůstanou neaktivní, takže to stačí na karty,
které dekódují jen A0–A7.

**ZRMD-1** (ověřeno z rovnic GAL na sapi.cz):
- Dekóduje jen A0–A7, /IOR a /IOW, **/AEN nepoužívá**. Cykly od Pico proto obslouží.
- Registry 61h–63h (adresa) jsou **jen zápisové**, 60h jsou data s autoinkrementem. Bity 6 a 7 v 63h jsou **MAP1/MAP2**.

### Pravidla pro firmware v režimu BM

1. Začít jen při /RES = H a /HLDA = H. Je-li /HLDA v L už předem, sběrnici má jiný DMA master (např. MFC-1A), a pak nic nedělat.
2. /HOLD stáhnout do L a čekat na /HLDA = L s timeoutem. Z80 uvolní sběrnici na konci aktuálního strojového cyklu.
3. Nejdřív /IOR a /IOW přepnout na výstup v H, pak A0–A7. Cykly dělat se stroby ≥ 300–500 ns (jako sběrnice 2 MHz),
   D0–D7 budit jen při zápisu.
4. Konec: A0–A7, D0–D7, /IOR a /IOW vrátit do Z, **teprve potom** uvolnit /HOLD.
5. **Krátké dávky.** Během HOLD Z80 neobnovuje DRAM (RAM-1Z apod.), proto držet HOLD nejvýš stovky µs a pak nechat CPU běžet.
6. **Obnovit stav ZRMD-1, který program rozpracoval.** DPI-1L vidí všechny cykly na sběrnici. Průběžně si pamatuje
   poslední zápisy do 61h–63h a počet přístupů na 60h a po dávce zapíše zpět stejný ukazatel a hlavně stejné bity MAP1/MAP2.
   Pokud zápis do 63h od posledního /RES neviděl, do 63h zapisovat nesmí.
7. Zastavení CPU zdrží přerušení a příjem skutečných sériových karet a nesmí přijít během operace s disketou.
   Přenosy dělat, když systém nic nedělá, nebo s potvrzením z webu.
8. Při /RES = L (SAPI v resetu nebo vypnuté) se /HLDA čte jako L. Proto rozhoduje vždy nejdřív /RES.

## Sériové rezistory D0–D7 (volitelné)

- **RN1 = 8× 100 Ω izolovaná síť v DIP16** (např. Bourns 4116R-1-101), DIL v SAPI stylu.
- Omezí proud při kolizi na sběrnici (chyba firmwaru, dvě karty na stejném portu) a tlumí zvonění 3,3V hran.
- Úbytek: zátěž D na sběrnici je řádově jednotky mA v úrovni L (LS vstupy), na 100 Ω to dělá desetiny voltu.
  Větší hodnotu (220 Ω) nepoužívat, pokud je na sběrnici hodně karet.
- Kdo rezistory nechce, osadí místo RN1 paticí DIP16 s drátovými propojkami nebo zkratuje pady (varianta „žádné obvody“).

## Napájení

- +5 V ze sběrnice (piny 15–18), GND (19, 20, 53, 54). ±12 V, −5 V ani S3–S6 se nepoužívají.
- D1 1N5817: +5 V → VSYS. Na Pico je interní Schottky z VBUS, takže USB a sběrnice tvoří diodové OR.
- C1 elektrolyt 47 µF + C2 100 nF na +5 V u D1, tedy u Pico. Na +5 V jiná zátěž není, proto patří k Pico, ne ke konektoru (rev 1.1).
- Odběr: Pico 2 W s WiFi špičkově ~300 mA, SD karta ~100 mA.

## Mechanika

- Karta 150 × 140 mm, 4 vrstvy (rev 1.0 a 1.1 dvouvrstvé), konektor FRB TY 517 6211 (rozteč 2,5 mm), klíč C6. Footprint a symbol
  jsou převzaté z DPI-1 (`lib/`: SAPI_Bus_62, FRB_TY5176211_SAPI, keepout kolem děr M1,6).
- Pico v patici u přední hrany jako na DPI-1 (anténa nad výřezem v DPS), jen o 30 mm níž, blíž k datům a adrese
  na konektoru. Pod anténou ani kolem ní není měď.
- Výška ≤ 15 mm (rozteč slotů 20 mm). Pico v patici má ~13–14 mm.
- **Prostor před USB konektorem Pico je volný** (x ~90–148, y ~94–116), aby se vešly i široké USB konektory. Proto je RN1 v rev 1.1 posunutá doleva dolů.
- Vedení sběrnice ke Pico je dlouhé ~90 mm. Při 2 MHz a pomalém slew rate to nevadí, backplane je delší.

## Rev 1.2 (2026-11-04, vyrobená, ověřená v SAPI 2026-11-18)

Revize před veřejným vydáním: zkušenosti z rev 1.1, jen mírné změny, firmware se nemění. Desky DPI-1 a DPI-1L mají
od rev 1.2 stejné číslo revize. **Signálové cesty zůstaly přesně jako v ověřené rev 1.1**, autorouter se nepouštěl.
Desku upravil skript `tools/rev12_pcb.py` přímo na rev 1.1 (jednorázově, na desce rev 1.2 už nic neudělá).

- **4 vrstvy:** F.Cu signály, **In1.Cu GND** přes celou desku, **In2.Cu napájení**, B.Cu signály. Všechny cesty
  a prokovy GND, +5V a +3V3 jsou pryč, THT vývody jdou do ploch přes tepelné můstky. Vnější rozlití GND zůstává.
  - In2.Cu: **+5V vlevo** (J1, C1, C2, D1), **+3V3 vpravo** (Pico pin 36, J4, RN2, C3, J2), dělicí čára x = 156.
    Řady vývodů Pico a lišt J3/J4 vedou přes celou pravou část a plocha mezi jejich vývody neprojde (rozteč 2,54 mm,
    vývody 1,6–1,7 mm a izolační mezera). Plocha +3V3 je proto i v pásu x 140–156, y 88–126 a obchází levé
    konce řad (bez něj se rozpadla na ostrůvky).
  - Signály na B.Cu přecházejí dělicí čáru In2. Při 4 MHz sběrnici a SPI 25 MHz je to bez významu.
  - Zakázaná oblast pod anténou Pico platí i pro vnitřní vrstvy (je celá ve výřezu desky).
- **microSD push-push Hirose DM3AT-SF-PEJM5** (JLCPCB C114218, Mouser 798-DM3AT-SF-PEJM5; footprint i 3D model jsou
  v knihovně KiCadu, popis footprintu omylem uvádí „push-pull“) místo Molex 104031-0811.
  - Má řadu kontaktů vzadu (Molex u otvoru) a pod tělem zakázané oblasti na F.Cu. Na původním místě by zasáhly
    úhlopříčky A4–A7, proto je slot posunutý po přední hraně dolů: střed (191,1; 137,5), rot 90, kontakty
    x = 183,38, y 134,72 (DAT2) až 142,43 (DAT1). Pořadí vývodů je stejné jako dřív.
  - Linky: MOSI, MISO a DAT1 z RN2 po F.Cu (45° jako dřív, pak rovně do vývodu), DAT2 z RN2 pin 5 po B.Cu vpravo
    od prokovů a prokovem nahoru, SCK z Pico po B.Cu (původní cesta zkrácená) a prokovem. GND a +3V3 slotu prokovy
    do ploch, horní stínění prokovem na GND, ostatní stínění přes rozlití. Kontakt vložené karty (9, 10) nezapojený.
  - Footprint má mezi vývody 8 a 9 jen 0,25 mm, proto má J2 vlastní izolační mezeru 0,2 mm.
  - Zasunutá karta vyčnívá asi 4,9 mm přes hranu: zatlačit = vysunout.
- **C3** (100 nF u SD) je pod slotem (184,5; 147,4), nad SW1.
- **R2 4k7, pull-down na /RES** (vývod 1 na cestě /RES u J1, (76,5; 90), vývod 2 do GND). Při vypnutém SAPI
  budič /RES na JPR-1V (74LS125) není napájený a /RES plaval, RP2350 A2 ho kvůli erratu E9 četl jako 1. S R2 čte L.
  Firmware R2 nepotřebuje (SAPI vypnuté pozná i podle /IOR a /IOW), proto lze neosadit. Na stole bez SAPI drží R2
  /RES v 0, zatímco /INT0 plave do 1: firmware 0.5.3 to bral jako zapnuté SAPI v resetu a každé 3 s držel WAIT a psal
  do logu; opraveno po 0.5.3 (firmware `15bb761`, hlídání jednou za stažený /RES). Hodnota kvůli E9:
  slabší pull-down by vstup RP2350 A2 nestáhl.
- Potisk „rev 1.2  2026-11  8bity.cz“, pole C1 (MPN EEU-FC1E470H) jako ve schématu.
- **Kontrola:** ERC 0 chyb, 1 varování (DAT3 na GND, záměr). DRC 0 chyb, 0 nespojených, schéma odpovídá desce,
  2 původní varování potisku u výřezu antény.

## Deska – stav (rev 1.0 2026-10-01, rev 1.1 2026-10-02, rev 1.2 2026-11-04)

- Soubory: `DPI-1L.kicad_pro`, `.kicad_sch` (A3, 1 list), `.kicad_pcb`. Vygenerováno skripty v `tools/`
  (převzaté z DPI-1), rev 1.2 skriptem `tools/rev12_pcb.py` na desce rev 1.1. Schéma generuje `tools/gen_sch.py`
  (drží se aktuální). Desku dál upravovat ručně v KiCadu, `build_pcb.sh` by ji přegeneroval dvouvrstvou.
- **ERC:** 0 chyb, 1 varování (DAT3 microSD na GND, záměr, stejně jako DPI-1).
- **DRC:** 0 chyb, 0 nespojených padů, 2 kosmetická varování potisku Pico u výřezu antény (jako DPI-1).
- Routing: Freerouting 2.4.1, 100 % (rev 1.1). Rev 1.2 bez autorouteru, napájení vnitřními vrstvami, GND rozlití
  i na vnějších vrstvách. Netclassy: signály 0,25 mm s izolační mezerou
  **0,3 mm** (Freerouting dostává 0,32 mm, protože zaokrouhluje pod limit), signály SD karty mezera 0,2 mm (pady microSD mají
  mezery 0,25 mm), +3V3 a GND 0,6 mm, +5V a VSYS 1,0 mm.
- Výstupy: `docs/DPI-1L_schema.pdf`, `docs/DPI-1L_BOM.csv`, náhledy `docs/DPI-1L_top.png`, `_bottom.png`, `_3d.png`,
  `_3d_bottom.png`. Výroba: `production/` (gerber zip pro JLCPCB, BOM Mouser, STEP, README), vygenerováno 2026-10-01.

| Ref | Díl | Pozice (KiCad mm, karta 50..200 × 50..190) | Pozn. |
|---|---|---|---|
| J1 | FRB TY 517 6211 | pin 1 (60; 82,5) | sběrnicová hrana |
| A1 | Pico 2 W v patici | pin 1 (150; 113), rot 90 | piny 1–20 (GP0–15) dole, 40–21 nahoře (y 95,22), výřez antény x 191–200, y 97–111,2 |
| RN1 | 8× 100 Ω DIP16 v patici | (90; 121) | piny 1–8 = D0–D7 (sběrnice), 16–9 = GP0–7. Bez odporů lze do patice zasunout propojky (piny 1↔16 … 8↔9). |
| R1 | 330 Ω | (72; 82,5) | u pinu 1 (/RTL) |
| C1, C2 | 47 µF, 100 nF | u anody D1 (130,5; 81) a (136; 85,5) | rev 1.1: u Pico, jediné zátěže na +5 V (proudové špičky WiFi), ne u konektoru |
| D1 | 1N5817 | (146; 80) | nad Pico (VSYS, pin 39) |
| J2, RN2, C3 | microSD push-push, 4× 10k SIP5, 100 nF | přední hrana pod Pico, slot střed (191,1; 137,5) rot 90, C3 pod slotem (184,5; 147,4) | volitelné (SD). Kontakty slotu vzadu (x 183,38). |
| R2 | 4,7 kΩ | vývod 1 (76,5; 90) na /RES, vývod 2 (76,5; 100,16) GND | rev 1.2, volitelný pull-down /RES |
| SW1 | Omron B3F-3150 | přední hrana | volitelné (RESET Pico) |
| JP1, JP2 | lišta 1×3 + zkratovací propojka | (183; 67) a (188; 67), nad J4 | rev 1.1: volba režimu INT (1–2, nahoře) / BM (2–3, dole) |
| J3 | lišta 1×20, 2,54 mm | pin 1 (150; 118,08), rot 90 | souběžně s piny Pico 1–20 (D0–7, A0–7, GND), 5,08 mm od řady patice (místo pro Dupont) |
| J4 | lišta 1×20, 2,54 mm | pin 1 (150; 90,14), rot 90 | souběžně s piny Pico 40–21 (VBUS, VSYS, 3V3, EN, SD, /RUN, /RTL, /RES, /INTA, /INT0, RDY, /IOW, /IOR, GND). Pin 6 (ADC_VREF) NC. |

- **Kusovník (BOM) Mouser:** čísla 4116R (652-4116R-1LF-100), 330R a patice DIP-16 (571-1-2199298-4) jsou podle shodné řady,
  potvrdí je košík Mouseru. FRB konektor Mouser nemá, mají ho místní prodejci.

## Otevřené body

- [x] Pull-upy /INT0 a RDY: 1k na JPR-1V (R8). /RTL: 10k + 20 µF na JPR-1V, proto je na kartě R1 330 Ω.
- [x] Datasheet RP2350: FT piny GP0–25 do 5,5 V při IOVDD 3,3 V, VIH 2,0 V a VIL 0,8 V, ADC piny nejsou FT.
- [x] Délka pulzu /RES po /RTL změřit (74LS123, R10 15k, CA 1 nF → odhad 5–7 µs). **2026-10-14:** asi 5 µs, /RES
  klesne 20,7 ms po stažení /RTL (`..\SAPI_DPI-firmware\docs\mereni.md`).
- [x] Rozmístění: Pico u přední hrany (anténa), o 30 mm níž než na DPI-1.
- [x] Gerbery pro JLCPCB vygenerované (rev 1.0 2026-10-01, objednáno; rev 1.1 2026-10-02).
- [x] Rev 1.2: pull-down na /RES ověřený 2026-11-04 na DPI-1L rev 1.1 s připájeným 4k7: při vypnutém SAPI čte
  /RES 0, zapnutí i krátké vypnutí firmware pozná (brána jako dřív), 10× reset přes /RTL bez falešného zapnutí,
  CP/M i `bench check` v pořádku. Po zapnutí naběhlo CP/M po „3“ i bez resetu (firmware `docs/mereni.md`).
- [x] Rev 1.2: výrobní data (gerbery se 4 vrstvami, vrtání, STEP) vygenerovaná 2026-11-04 (`production/`).
- [x] Rev 1.2: vyrobená (desky z Číny 2026-11), první kus osazený a na stole s firmwarem 0.5.3 v pořádku
  (2026-11-18: kontrola desky, SD v push-push slotu 24 MHz bez chyb, Wi-Fi, R2 drží /RES v 0;
  `..\SAPI_DPI-firmware\docs\mereni.md`).
- [x] Rev 1.2: ověřená v SAPI 2026-11-18 (místo rev 1.1, firmware 0.5.3 s opravou hlídání /RES): zapnutí
  s branou (WAIT 309 ms), bus master (ZRMD-1 4 MB bez rozdílu), úplný test funkcí a regrese CP/M jako na rev 1.1.
- [x] Ze schématu ZRMD-1 ověřit, zda /RES nuluje registry 61h–63h (a tím MAP1/MAP2). Důležité pro pravidlo 6 režimu BM.
  ZRMD-1 /RES nuluje 63h (A16–A21, MAP), ZRD-1V nic (SAPIemu `docs/desky/ZRMD-1.md`, deska autora 2026-10-11).
- [x] Footprint FRB ověřen podle katalogu TESLA a desky DTR-1 (viz podklady.md). Kupovat **TY 517 6211/62** (M1,6, ne varianta 6241 s M2,5).
- [x] Před objednáním: čísla v košíku Mouseru (všechna platná, objednáno 2026-10-02).
- [x] Společné portové rozhraní DPI-1 / DPI-1L (adresa, např. okno v 80h–BFh, konfigurovatelné). Rozhodnuto
  2026-10-15: okno B0–BFh, Repository API na B0h/B1h (`..\SAPI_DPI-firmware\docs\porty.md`).
- [x] Měřicí lišty pro logický analyzátor: J3/J4 souběžně s paticí Pico (jako DPI-1), na potisku je u každého pinu název signálu.
  Datové piny jsou na straně Pico od RN1, tedy za odpory 100 Ω, ne přímo na sběrnici.

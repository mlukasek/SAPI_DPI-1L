# DPI-1L – souhrn práce a předávka (stav k 2026-11-18: rev 1.2 vyrobená, ověřená a v SAPI místo rev 1.1, firmware 0.5.3 a po něm: oprava hlídání /RES, hlídání Wi-Fi, soubory po síti na webu a FTP)

Shrnutí rozhodnutí a stavu, abychom mohli pokračovat z jiného počítače. Podrobnosti:
- [navrh.md](navrh.md) – rozhodnutí, mapa GPIO, pravidla pro firmware (režim INT i BM), reset, rozmístění, otevřené body
- [emulace_desek.md](emulace_desek.md) – které desky SAPI-1 jde na DPI-1L emulovat (rešerše všech desek ze sapi.cz)
- [podklady.md](podklady.md) – pinout sběrnice, formát karty, mapa I/O, ověření footprintu FRB podle katalogu TESLA

## Stav

| Co | Stav |
|---|---|
| HW rev 1.0 | navrženo 2026-10-01, **objednáno** (JLCPCB) |
| HW rev 1.1 | navrženo 2026-10-02, **objednáno** (JLCPCB, jedna zásilka s rev 1.0). Výrobní data v `production/`. |
| HW rev 1.2 | **vyrobená a ověřená v SAPI 2026-11-18** (první kus, RP2350 A2, chová se jako rev 1.1). Navrženo 2026-11-04 ve větvi `rev-1.2`: **4 vrstvy** (In1 GND, In2 +5V / +3V3), **microSD push-push** Hirose DM3AT-SF-PEJM5, **pull-down 4k7 na /RES** (R2, volitelný). Signálové cesty z rev 1.1 beze změny, firmware beze změny. Před veřejným vydáním, stejné číslo revize jako DPI-1. Výrobní data hotová ([navrh.md](navrh.md), oddíl Rev 1.2). |
| Součástky | **objednány 2026-10-02 u Mouseru**, jedna sada DPI-1 + jedna DPI-1L v jednom košíku. Náhrady za díly, které nebyly skladem, jsou už v BOM: C1 **EEU-FC1E470H** (místo EEU-FR1E470) a pro DPI-1 U7/U8 **SN74HCT574N** (místo CD74HCT574E). Všechna čísla Mouser přijal. Konektory FRB TY 517 6211/62 Mouser neměl, mají je místní prodejci; obě desky jsou osazené a běží v SAPI. |
| Deska | rev 1.1 osazená 2026-10-14 a **oživená v SAPI 2026-10-15**: ověřené všechny vstupy i výstupy (A0–A7, D0–D7, /IOR, /IOW, /RES, /RTL, RDY, /HOLD+/HLDA, /INT0+/INTA) a microSD (i s CS na GND). Pico na první desce má RP2350 **A2** (erratum E9: nepoužívat pull-down). |
| Firmware | samostatné repo [SAPI_DPI-firmware](https://github.com/mlukasek/SAPI_DPI-firmware) (GPLv3), aktuálně **0.5.3** (2026-10-28, [vydání](https://github.com/mlukasek/SAPI_DPI-firmware/releases)). Historie: od 2026-10-15 jeden firmware ve složce `firmware/`, verze 0.2, od 2026-10-18 0.3.0, od 2026-10-20 0.4.0 (společný s DPI-1; Verze 0.3.0 (2026-10-18) přidala hlavně kartu DPI-1. Pro DPI-1L z ní plyne bus master ZRD-1V po 512 B (znaky z terminálu se při záloze neztrácí), opakování zálohy při dlouhém WAIT a `bus poke` až 64 bajtů. Na DPI-1L je 0.3.0 ověřená v SAPI 2026-10-18 v noci (regrese ve firmwaru `docs/mereni.md`). Po 0.3.0 (2026-10-19): PMD32-SD v přerušení časovače, takže „R/W err!“ při souběhu s prací DPI na SD už nenastane (ověřeno na DPI-1, na DPI-1L zatím ne); RAM podle zapnutých karet, `card add/remove`, dva kusy DPP-1, IDE-1, DSM-1 a RAM disků, studený start (na DPI-1L jen přeloženo). 2026-10-20: MCP server, oprava zámku mezi jádry, RAM disk zapisuje na SD z kopie a nejpozději 4 s po změně (na DPI-1L přeloženo); jen DPI-1: `bench test`, paměť SAPI a obraz obrazovek na webu; večer web česky i anglicky (obě karty) a jen
DPI-1 lehký debugger; emulovaná RMD-1 ověřená na DPI-1 se systémy ZPS-4, CP/M R. Peřiny a ELIS. Regrese na DPI-1L
2026-10-20 večer prošla celá, včetně studeného startu.). Umí: Repository API (Unicard) na B0h/B1h se soubory na microSD, `DPI.COM` pod CP/M, Wi-Fi, TCP/DNS, síťovou hru NET, čas z NTP, SD kartu jako USB disk pro PC a emulované karty RPD-1 (řadič 8" disket, 20h a 3Ch), DPP-1 + PMD32-SD (28h), IDE-1 (58h), DSM-1 / DSM-1V s kazetou, DSP-1 (48h), RAM disk ZRD-1V / ZRMD-1, hodiny RTC 72421 (70h) a RTC-1 (A0h). Propojky JP1/JP2 trvale v BM. Bus master v hlavním firmwaru: záloha a nahrání fyzické ZRD-1V (4 MB za 7 s, `.bin`
i Intel HEX). Demo Bad Apple běží plynule z emulovaného RAM disku (fyzická ZRD-1V venku). Vývoj šel po krocích `01_hello` až `21_rtc` (git tag `kroky-01-21` ve firmwaru), měření a časování v `docs/mereni.md` a `docs/casovani.md` firmwaru. Hotová je i kontrola kolizí portů s fyzickými kartami (`[bench]`). **2026-10-16:** síťový BomberNet
(`..\SAPI-BomberNet`) hraje na SAPI s DPI-1L proti SAPIemu přes relay `api.mzpico.com`. Večer nová konzole,
**telnet** (`telnet dpi`) a **web** `http://dpi/` (stav, karty, výměna disket a kazet, mapa portů, rám, síť, SD,
konfigurace, konzole v prohlížeči; `docs/funkce/web.md` firmwaru), barevná konzole na webu a rám jako čelní panely
karet; 2026-10-17 správce souborů na SD (stažení, nahrání, mazání, složky), editor `DPI.INI` a `http://dpi.local/` (od 2026-10-20 `http://dpi1l.local/`, `[web] name=dpi1l`)
(dvě DPI se stejným jménem: druhé `dpi-2`). Odpoledne: CP/M přes Wi-Fi (linka na USB i telnetu, UTF-8),
stav karet přes restart DPI, vypínání karet z webu, VSYS z napájení sběrnice 4,8–4,9 V. Analyzátorem na J4:
3V3 pro SD kartu při zátěži nejníž 3,24 V (rezerva >0,5 V), napájení jako příčina poruchy karty vyloučené.
Večer tiskárna LST: (ECMON `OUT 03h` na JPR-1V, DPI jen poslouchá): tiskové úlohy do souborů na SD a živě na TCP 9100. Obrázek celé karty `docs/DPI-1L_karta.png` a ikona `docs/DPI-1L_ikona.svg` (`tools/render_card.py`). Pozdě večer RAM disk na webu: stažení a nahrání
emulovaného i fyzického (bus master) jako Intel HEX ve formátu autorových obrazů, CRC32 celého přenosu, mapa
paměti firmwaru (statická RAM 497 KB z 512, halda 15 KB). Fyzická ZRD-1V zpět v rámu, emulace vypnutá; obsah
porovnán se staršími obrazy, nic poškozené. **Další:** spolehlivost SD karty, další karty (RMD-1), gamepad přes
Bluetooth později. RMD-1 (1 MB na 40h) emulovaná a ověřená testem ze Z80 i CP/M J. Bíby (boot z 8" diskety přes emulovaný
RPD-1, C: na RMD-1). SD karta SanDisk Ultra 32 GB
potřetí zamrzla při zápisu: analyzátor ukázal dobré napájení, takt i příkazy, ale MISO stále v 1 (zamrzlý řadič
karty). Vyměněna za Patriot VX V30 16 GB. |

## Hlavní rozhodnutí (s důvody)

- **Pico 2 W přímo na sběrnici, bez logických obvodů.** RP2350 má GP0–GP25 oficiálně 5V tolerantní, ale jen při napájeném IOVDD
  (datasheet kap. 14.8.2, 14.9.1, Table 1436). GP26–29 tolerantní nejsou, proto je na nich SD karta. VIH = 2,0 V a VIL = 0,8 V, tedy prahy TTL.
- **Formát 150 × 140 mm**, Pico v patici, anténa nad výřezem u přední hrany (jako DPI-1).
- **Jen I/O porty:** A0–A7, D0–D7, /IOR, /IOW, RDY, /RES, /RTL, a podle propojek /INT0 + /INTA nebo /HOLD + /HLDA.
  Bez paměti (A8–A15, /MR, /MW), MAP1/2 a NMI.
- **Rev 1.1, propojky JP1/JP2:** režim INT (1–2) = /INT0, /INTA. Režim BM (2–3) = /HOLD, /HLDA, tedy částečný bus master pro I/O cykly.
  Pico zastaví CPU a samo přistupuje na portové karty, hlavně kvůli čtení a zápisu RAM disku ZRMD-1. Obě propojky musí být ve stejné
  poloze a stejný režim musí být nastavený i ve firmwaru.
- **/RTL zůstává vždy** (GP22, přes **R1 330 Ω**). Je to jediný skutečný reset z karty. R1 omezuje proud při vybíjení
  20 µF na JPR-1V (R13 100 Ω, R14 10k, CC 20 µF, synchronizace s /M1). Tranzistor místo toho nemá smysl, protože žádný volný pin na 3,3 V není
  (GP23–25 a GP29 patří CYW43, GP26–28 SD kartě).
- **/RES** je informace „systém v resetu“ (/CLR z JPR-1V přes 74LS125). Po /RTL je to jen krátký pulz (µs), po zapnutí ~350 ms.
  Při vypnutém SAPI je 0 V, firmware podle něj pozná, že nesmí budit sběrnici.
- **RN1 8× 100 Ω** (DIP16 v patici) na D0–D7, volitelně místo něj propojky. **D1 1N5817** do VSYS: USB a sběrnice současně.
- **Měřicí lišty J3/J4** souběžně s paticí Pico (logický analyzátor), na potisku jsou názvy signálů.
- **RS-232 na DPI-1L není** (nejsou piny a chtělo by to MAX3232). Konzole půjde přes USB CDC nebo telnet.
- **Footprint FRB TY 517 6211 je ověřený** podle katalogu TESLA (sv. 3, str. 620–626) a desky DTR-1. Kupovat **TY 517 6211/62**,
  ne variantu 6241 (ta má matici M2,5).
- Rozmístění rev 1.1:
  - prostor před USB konektorem Pico je volný, RN1 je proto posunutá na (90; 121),
  - C1 a C2 jsou u D1, protože Pico je jediná zátěž na +5 V,
  - C3 je těsně u microSD,
  - nápis SBERNICE u konektoru je odstraněný.

## Popis karty (pro ostatní)

DPI-1L se počítači SAPI-1 tváří jako jeho vlastní portové karty: RAM a ROM disky (ROM-1, RMD-1, ZRMD-1), sériové karty
(DSM-1), RTC a řadiče disket. Obrazy ukládá na microSD. Přes WiFi nabízí:
- terminál přes telnet nebo USB,
- webové rozhraní pro obrazy disků,
- čas z NTP,
- tisk do souboru nebo na síť,
- reset SAPI na dálku.

V režimu BM umí zastavit CPU a číst nebo zapisovat skutečný RAM disk ZRMD-1, třeba pro zálohu nebo nahrání systému přes WiFi.

## Otevřené body

- [x] Ze schématu ZRMD-1 (`https://sapi.cz/sapi/pdf/zrmd-1.pdf`) ověřit, zda /RES nuluje registry 61h–63h, a tím i MAP1/MAP2
  (pravidlo 6 režimu BM). **Podle SAPIemu (`docs/desky/ZRMD-1.md`):** ZRMD-1 /RES nuluje registr 63h (A16–A21, MAP),
  ZRD-1V nic nenuluje (ověřeno na desce autora 2026-10-11).
- [x] Změřit délku pulzu /RES po /RTL (odhad 5–7 µs, 74LS123 s R10 15k a CA 1 nF). **2026-10-14:** reset z DPI-1L přes
  R1 funguje, /RES klesne 20,7 ms po stažení /RTL, pulz asi 5 µs (přerušení, ±2 µs; analyzátorem dříve 6,2 µs).
  /RTL se po uvolnění vrací pomalu (20 µF a 10k, τ ≈ 200 ms). Podrobnosti v `..\SAPI_DPI-firmware\docs\mereni.md`.
- [x] Kam s firmwarem: **samostatné repo `SAPI_DPI-firmware`** společné pro DPI-1 i DPI-1L, typ desky se volí při překladu
  (rozhodnuto 2026-10-14).
- [x] Společné portové rozhraní DPI-1 / DPI-1L viditelné ze Z80. **Analýza všech karet 2026-10-15**
  (`../SAPI_DPI-firmware/docs/porty.md`): doporučeno okno **B0–BFh**, Repository API na **B0h/B1h**, záloha D8–DFh.
  80–8Fh ne (DMT-1 zrcadlí), A0h je RTC-1. **Rozhodnuto 2026-10-15: okno B0–BFh, API B0h/B1h.**
- [x] Mouser: všechna čísla platná, objednáno 2026-10-02.
- [ ] **Procesor 8080** (karta s 8080 místo JPR-1V): DPI-1L je ověřená jen se Z80.
- [ ] **Režim INT** (propojky JP1/JP2 v 1–2, /INT0 + /INTA) se od 2026-10-15 nepoužívá, DPI-1L je trvale v BM.
- [x] **RDY při studeném startu** na analyzátoru: DPI-1L drží WAIT přímo z Pico (open-drain). **2026-10-20 Saleae:**
  WAIT od 66,5 ms po zapnutí (dřív, než skončí power-on reset 290 ms) po 1254 ms, Z80 stihl jen 1 fetch, pak
  reset /RES 20,6 ms po uvolnění; log DPI-1L ukazuje stejných 1254 ms (firmware `docs/mereni.md`).
- [ ] **SD karta za běhu přestala odpovídat** (2026-10-15 a 16, firmware v0.2): stovky tisíc chyb FatFs 1 (chyba
  disku), RAM disk čekal na blok, pomohlo jen úplné vypnutí (USB i SAPI). Karta v PC bez chyb. **CS (DAT3) je trvale
  na GND**, takže ovladač kartu po chybě nemůže odpojit (CS do 1) a srovnat, a reset Pico jí nevezme napájení.
  SPI jede na 25 MHz. Volný GPIO na CS není (GP0–22 sběrnice, GP23–25 a GP29 CYW43, GP26–28 SD).
  - Firmware: SPI 12,5 MHz, zotavení po chybě (ukončovací token zápisu, řada FFh, znovu CMD0, opakování), zápis
    první chyby. Měření v `..\SAPI_DPI-firmware\docs\mereni.md`.
  - Pro případnou rev 2: napájení microSD spínané z Pico (vypnutí karty), nebo CS na GPIO, pokud se nějaký uvolní.
  - **2026-10-16:** firmware má diagnostiku a zotavení z lehčích chyb. Zaseknutá karta odpovídá jen FFh (nedrží DO)
    a vrátí ji jen vypnutí. Zátěžové testy (5 min se zatíženou Wi-Fi, 10× XMODEM) poruchu nevyvolaly.
  - **2026-10-17:** analyzátor na J4: napájení při zátěži v pořádku (3V3 nejníž 3,24 V). Večer třetí porucha při
    zápisu: 3V3 3,23–3,30 V, SCK a MOSI běží, **MISO trvale 1** (karta nic nevysílá), tedy zamrzlý řadič karty.
    SanDisk Ultra 32 GB vyměněna za **Patriot VX V30 16 GB**, s ní zatím bez chyby (i 2026-10-20 regrese DPI-1L
    s firmwarem 0.4.0: souběh, RMD-1 1 MB přes SD, `sd` bez chyb). Dlouhou zátěž na DPI-1L ukáže noční test.
  - Pro rev 2 platí dál: CS na GPIO nebo spínané napájení microSD, aby šla zamrzlá karta probrat bez vypnutí.

## Oživení (hotovo 2026-10-15)

Kroky firmwaru (`01_hello` …) jsou v repu firmwaru pod tagem `kroky-01-21`.

1. Bez Pico a bez zasunutí do SAPI: zkontrolovat zkraty +5V a +3V3 proti GND.
2. Pico jen na USB, deska mimo SAPI: nahrát testovací firmware, ověřit LED a USB. Všechny piny sběrnice musí zůstat vstupy.
   *Hotovo 2026-10-14 (01_hello). Pico na první desce má RP2350 **A2** (CHIP_ID 0x20004927), přestože bylo koupené u Mouseru
   v říjnu 2026. Kvůli erratu E9 nepoužívat interní pull-down. Náhradu s A3/A4 Martin řeší.*
3. Zasunout do SAPI (JP3 na ARB-1C v poloze 2–3): napájení přes D1, pak jen pasivně poslouchat. Logickým analyzátorem na J3/J4
   ověřit /IOR, /IOW, A0–A7 a D0–D7 při běžném provozu.
   *Hotovo 2026-10-14 bez analyzátoru: PIO odposlech (krok 03_sniffer) a testovací ROM `iotest` přes PicoROM ověřily všechny
   vstupy A0–A7, D0–D7 a /IOW, přerušení GPIO /IOR, /RES a /RTL, reset SAPI z Pico přes /RTL funguje.*
4. Teprve potom první emulovaný port (čtení), RDY a nakonec /INT0 a režim BM. Pravidla pro firmware jsou v `navrh.md`.
   *Hotovo 2026-10-15 (firmware kroky 04–08): emulovaný port (data 120–128 ns po /IOR), RDY, /HOLD+/HLDA (bez buzení
   sběrnice, JP3 na ARB-1C v AEN), /INT0+/INTA (IM 1) a microSD. Vlastní cykly bus masteru jsou ve fázi 2.*

## Nástroje na novém PC

- KiCad 10 (`C:\Program Files\KiCad\10.0\`), Python 3.
- Autorouting jen při přegenerování desky (`tools/build_pcb.sh`, **přepíše ruční změny**): Freerouting 2.4.1
  (`https://github.com/freerouting/freerouting/releases`) a Java 25 (přenosná Temurin JRE z adoptium.net).
  Na PC, kde vznikla rev 1.1, byly jen dočasně v `%TEMP%\dpi1l`.
  Spuštění: `JAVA=…/bin/java.exe FREEROUTING=…/freerouting-2.4.1.jar TMP=… sh tools/build_pcb.sh`.
  Freerouting je deterministický. Když zůstane nespojená síť, posunout nepatrně součástku v `tools/gen_pcb.py` (naposledy RN1).
- Náhled PDF pro kontrolu: `python -m pip install pymupdf` (na Windows chybí pdftoppm).
- Výrobní data a kusovník (BOM): postup je v `production/README.md`, BOM generuje `python tools/gen_bom.py`.
- Košík Mouseru jde naplnit přes Claude in Chrome: pole rychlého přidání v košíku (č. Mouser + počet + Přidat) funguje jen se skutečnými
  kliknutími, ne skriptem. Odebrání položky otevírá **potvrzovací dialog prohlížeče**, takže ho dělá autor ručně. Automatické dotazy
  (curl) Mouser blokuje.

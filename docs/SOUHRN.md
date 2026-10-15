# DPI-1L – souhrn práce a předávka (stav k 2026-10-02, desky i součástky objednány)

Shrnutí rozhodnutí a stavu, abychom mohli pokračovat z jiného počítače. Podrobnosti:
- [navrh.md](navrh.md) – rozhodnutí, mapa GPIO, pravidla pro firmware (režim INT i BM), reset, rozmístění, otevřené body
- [emulace_desek.md](emulace_desek.md) – které desky SAPI-1 jde na DPI-1L emulovat (rešerše všech desek ze sapi.cz)
- [podklady.md](podklady.md) – pinout sběrnice, formát karty, mapa I/O, ověření footprintu FRB podle katalogu TESLA

## Stav

| Co | Stav |
|---|---|
| HW rev 1.0 | navrženo 2026-10-01, **objednáno** (JLCPCB) |
| HW rev 1.1 | navrženo 2026-10-02, **objednáno** (JLCPCB, jedna zásilka s rev 1.0). Výrobní data v `production/`. |
| Součástky | **objednány 2026-10-02 u Mouseru**, jedna sada DPI-1 + jedna DPI-1L v jednom košíku. Náhrady za díly, které nebyly skladem, jsou už v BOM: C1 **EEU-FC1E470H** (místo EEU-FR1E470) a pro DPI-1 U7/U8 **SN74HCT574N** (místo CD74HCT574E). Všechna čísla Mouser přijal. **Chybí konektory FRB TY 517 6211/62** (2 ks), sehnat jinde. |
| Firmware | od 2026-10-14 v samostatném repu `..\SAPI_DPI-firmware` (`github.com/mlukasek/SAPI_DPI-firmware`, soukromé, GPLv3), výukové kroky podle `docs/plan.md` tamtéž. **Oživení (fáze 1) hotové 2026-10-15:** ověřené všechny vstupy i výstupy desky v SAPI, tedy A0–A7, D0–D7 (čtení i buzení), /IOR, /IOW, /RES, /RTL (reset z Pico), RDY (WAIT), /HOLD+/HLDA, /INT0+/INTA a microSD (funguje i s CS na GND). Časování v `docs/casovani.md` firmwaru. **Fáze 2 (2026-10-15):** bus master funguje, záloha ZRD-1V (4 MB za 8,6 s na SD, i do PC) a zápis do ZRD-1V (ze SD i z PC, ověřený). **2026-10-15 rozbor:** Repository API podle originálu Unicardu NOBOMI (včetně větve `net-bombernet`), emulace karet s propojkami trvale v BM (software přerušení karet nepoužívá), nejlepší kandidáti IDE-1 a PMD32-SD. **Hotovo 2026-10-15 (kroky 13–16):** rámec portů (PIO + DMA, jádro 1, takt 250 MHz), Repository API na B0h/B1h se soubory na microSD (jména v KOI-8čs2), `DPI.COM` pod CP/M, Wi-Fi, TCP/DNS a NET (síťová hra přes `api.mzpico.com`), konfigurace `/DPI/DPI.INI` (heslo v `SECRET.INI`), SD karta jako USB disk pro PC (`DPI SDCARD PC/SAPI`). **Kroky 17–19:** emulované karty DPP-1 s PMD32-SD (28–2Fh),
IDE-1 (58–5Fh, disky B: a C: z obrazu na SD) a DSM-1 / DSM-1V (linka na druhém COM portu USB nebo přes telnet,
kazeta DSM-1 jako soubor `.DTP`), vše s propojkami v BM. **Krok 20:** RAM disk ZRD-1V / ZRMD-1 z obrazu 4 MB na SD
(cache 192 KB s předčítáním, sekvenční čtení bez čekání). **Krok 21:** hodiny RTC 72421 ze ZRMD-1 na 70h, čas DPI
z NTP (i pro Unicard a časy souborů). **Další:** kontrola kolizí portů, další karty (krok 22+). Podrobnosti v `README.md` a `docs/plan_faze2.md` firmwaru. |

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

- [ ] Ze schématu ZRMD-1 (`https://sapi.cz/sapi/pdf/zrmd-1.pdf`) ověřit, zda /RES nuluje registry 61h–63h, a tím i MAP1/MAP2
  (pravidlo 6 režimu BM).
- [x] Změřit délku pulzu /RES po /RTL (odhad 5–7 µs, 74LS123 s R10 15k a CA 1 nF). **2026-10-14:** reset z DPI-1L přes
  R1 funguje, /RES klesne 20,7 ms po stažení /RTL, pulz asi 5 µs (přerušení, ±2 µs; analyzátorem dříve 6,2 µs).
  /RTL se po uvolnění vrací pomalu (20 µF a 10k, τ ≈ 200 ms). Podrobnosti v `..\SAPI_DPI-firmware\docs\mereni.md`.
- [x] Kam s firmwarem: **samostatné repo `SAPI_DPI-firmware`** společné pro DPI-1 i DPI-1L, typ desky se volí při překladu
  (rozhodnuto 2026-10-14).
- [ ] Společné portové rozhraní DPI-1 / DPI-1L viditelné ze Z80. **Analýza všech karet 2026-10-15**
  (`../SAPI_DPI-firmware/docs/porty.md`): doporučeno okno **B0–BFh**, Repository API na **B0h/B1h**, záloha D8–DFh.
  80–8Fh ne (DMT-1 zrcadlí), A0h je RTC-1. **Rozhodnuto 2026-10-15: okno B0–BFh, API B0h/B1h.**
- [x] Mouser: všechna čísla platná, objednáno 2026-10-02.
- [ ] Sehnat 2× konektor FRB TY 517 6211/62 (Mouser je nemá).

## Až budou desky osazené (oživení)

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

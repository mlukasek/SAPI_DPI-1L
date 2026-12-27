# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# SAPI_DPI-1L – kontext projektu

Light verze karty **DPI-1** pro SAPI-1 (sběrnice ARB-1C, CPU deska JPR-1V se Z80): **Raspberry Pi Pico 2 W**
přímo na sběrnici, bez logických obvodů (jako MZPico-800-Frugal-Board), jen I/O porty.
Autor: Martin Lukášek (mlukasek, 8bity.cz). Komunikace s autorem **česky**.

## Kde co je

- **Souhrn, stav, otevřené body a postup oživení: `docs/SOUHRN.md`. Začni tady.**
- Návrh, rozhodnutí, mapa GPIO, pravidla pro firmware (režim INT i BM): `docs/navrh.md`.
- Seznam desek SAPI-1 emulovatelných na DPI-1L: `docs/emulace_desek.md`.
- Rešerše (pinout FRB, formát karty, mapa I/O): `docs/podklady.md` (kopie z DPI-1).
- Plná verze `..\SAPI_DPI-1`: KiCad 10 projekt, knihovna `lib/` (SAPI_Bus_62, FRB_TY5176211_SAPI) a generační skripty
  `tools/`, které jde převzít. Jinak ji ber jako referenci.

## Nástroje a příkazy

Projekt je hardware (KiCad 10), bez firmwaru, build ani testy nejsou. Zdrojem pravdy jsou `DPI-1L.kicad_sch`
a `DPI-1L.kicad_pcb`.

- KiCad CLI: `C:/Program Files/KiCad/10.0/bin/kicad-cli.exe`. Skripty, které pracují s DPS (`gen_pcb.py`,
  `route.py`, `silk.py`), se spouštějí KiCad Pythonem `C:/Program Files/KiCad/10.0/bin/python.exe`.
- BOM pro Mouser: `python tools/gen_bom.py` → `production/DPI-1L_BOM_Mouser.csv` a `.xlsx` (`tools/xlsx.py`, bez
  knihoven) a tabulka v `README.md` mezi značkami BOM, z polí Manufacturer, MPN a Mouser ve schématu.
- Gerbery, vrtání a STEP: přesné příkazy `kicad-cli` jsou v `production/README.md`. Spouštět jen na pokyn autora.
- Náhled PDF: `python -m pip install pymupdf` (na Windows chybí pdftoppm).
- `gen_sch.py` drží schéma aktuální (rev 1.2, spuštění dá stejný soubor). `gen_pcb.py` a `build_pcb.sh` dělají
  dvouvrstvou desku rev 1.0/1.1 a **přepíšou ruční změny**, na hlavní soubory je nespouštět. Rev 1.2 vznikla
  z rev 1.1 skriptem `tools/rev12_pcb.py` (bez přeroutování).

## Preference autora (dodržovat)

- Formát 150 × 140 mm, THT, DIL (SAPI styl). SMD jen microSD.
- **Výrobní data (gerbery, zip) negenerovat a negit-pushovat, dokud to autor výslovně neřekne.**
  Lokální commity jsou v pořádku.
- Důležité poznatky zapisovat do `docs/` (na projektu se pracuje z více počítačů).
- Česky správně: „routovat, naroutovat, přeroutovat“ (bez háčku nad r).
- Ptát se na cokoli nejasného. Doporučení dávat jako první možnost.

## Stav

- 2026-10-01: rev 1.0 navržena a **objednána**. 2026-10-02: **rev 1.1** (propojky JP1/JP2 INT/BM, RN1 mimo USB, C1/C2 u D1,
  C3 u SD, bez nápisu SBERNICE) navržena a **objednána**. Výrobní data v `production/` odpovídají rev 1.1.
- 2026-10-02: součástky objednány u Mouseru (sada DPI-1 + DPI-1L), BOM odpovídá objednaným dílům. Konektory FRB nejsou
  u Mouseru, mají je místní prodejci.
- Úpravy dělat ručně v KiCadu. `tools/build_pcb.sh` desku přegeneruje a ruční změny ztratí (viz `tools/README.md`).
- **2026-11-04: rev 1.2** ve větvi `rev-1.2` (Martin: sjednotit DPI-1 i DPI-1L na rev 1.2 a vydat veřejně; jen
  mírné změny, signálové cesty neměnit, autorouter nepouštět): 4 vrstvy (In1 GND, In2 +5V / +3V3), microSD
  push-push Hirose DM3AT-SF-PEJM5 (Mouser 798-DM3AT-SF-PEJM5, 16 001 ks, 90,50 Kč), R2 4k7 pull-down na /RES
  (volitelný, Martin ho ověří). ERC a DRC čisté, BOM pro Mouser hotový. Výrobní data rev 1.2 vygenerovaná 2026-11-04 (Martin), zatím neobjednaná. Popis
  v `docs/navrh.md` (Rev 1.2). Další krok: totéž pro DPI-1 (`..\SAPI_DPI-1`).
- 2026-10-14: deska osazená a oživená. Firmware je v samostatném repu `..\SAPI_DPI-firmware`
  (`github.com/mlukasek/SAPI_DPI-firmware`), tam je stav, plán (`docs/plan.md`) a měření (`docs/mereni.md`).
  Ověřeno v SAPI: všechny vstupy A0–A7, D0–D7, /IOR, /IOW, /RES, /RTL a reset SAPI z Pico přes /RTL.
  Pico na první desce má RP2350 **A2** (erratum E9).
- 2026-10-15: oživení hotové (všechny signály, RDY, BM, INT, microSD). Firmware fáze 2: bus master, záloha a zápis
  RAM disku ZRD-1V (ze SD i z PC) fungují. Další: Repository API na B0h/B1h.
- 2026-10-15 rozbor: Repository API podle originálu Unicardu NOBOMI (`..\unicard-mk3b`, větev `net-bombernet`),
  MZPico jen inspirace. Emulace karet: propojky JP1/JP2 mohou zůstat trvale v BM, software přerušení karet
  nepoužívá. Podrobně `..\SAPI_DPI-firmware\docs\` (`unicard.md`, `emulace_karet.md`, `konfigurace.md`). Stav a plán v repu firmwaru
  (`CLAUDE.md`, `docs/plan_faze2.md`). Zjištění pro hardware: /RES při vypnutém SAPI plave (zapsáno v `docs/navrh.md`).
- 2026-10-15 večer: firmware kroky 13–16 hotové (Repository API, `DPI.COM`, Wi-Fi, TCP/DNS, NET, `/DPI/DPI.INI`,
  SD karta jako USB disk pro PC). Další: emulace karet, propojky JP1/JP2 zůstávají v BM. Stav v repu firmwaru.
- 2026-10-15 večer: firmware kroky 17–19 hotové, první emulované karty: DPP-1 s PMD32-SD (28–2Fh), IDE-1 (58–5Fh,
  disky B: a C:), DSM-1 / DSM-1V (druhý COM port USB nebo telnet, kazeta `.DTP`). Propojky JP1/JP2 v BM.
  Krok 20: RAM disk ZRD-1V / ZRMD-1 z obrazu na SD s cache a předčítáním. Krok 21: hodiny RTC ze ZRMD-1 (70h),
  čas DPI z NTP.
- 2026-10-15: firmware sloučen do jedné složky `firmware/` (v0.2), kroky jen pod tagem `kroky-01-21`. README obou
  rep přepsaná jako klasická GitHub README (popis, stav, stavba, plány).
- 2026-10-15: emulace řadiče disket RPD-1 (20–25h, 3C–3Fh, bez DMA): ECMON volba 1, disky B: a C: z obrazů `.8SD`,
  čtení i zápis ověřené. Seznam hotových karet v `docs/emulace_desek.md` a v README firmwaru.
- 2026-10-15: RTC-1 (A0h) a DSP-1 (48h–4Ch) ověřené programy J. Bíby (`RTCZ`, `DOPCP`, `DOCPMP`).
- 2026-10-15: bus master (BM) v hlavním firmwaru vedle emulace: záloha a nahrání fyzické ZRD-1V (`.bin`, `.hex`).
- 2026-10-15: kontrola kolizí portů s fyzickými kartami v rámu (`[bench]` v `DPI.INI`), karta s kolizí se nepřipojí.
- 2026-10-16: **síťový BomberNet hraje na skutečném SAPI s DPI-1L** proti SAPIemu 0.6.0 přes relay
  `api.mzpico.com` (hra v repu `..\SAPI-BomberNet`, opravy NET ve firmwaru). Hardwarové zjištění: SD karta za běhu
  dvakrát přestala odpovídat (pomohlo jen vypnutí); CS je trvale na GND, takže kartu nejde odpojit a srovnat, a volný
  GPIO na DPI-1L není. Zotavení se řeší ve firmwaru (`docs/SOUHRN.md`, Otevřené body). Další krok: Saleae na
  lišty J3/J4 (SPI karty a analogově 3V3/VSYS), postup v `..\SAPI_DPI-firmware\docs\plan_faze2.md`.
- 2026-10-16: konzole DPI přepracovaná (výzva `DPI>`, po `expert` `DPI#`, nápověda, Tab, historie, barvy, stará
  jména jako skryté aliasy). Večer jednotný vzhled výpisů, údaje o SD kartě, `ramdisk save|load` místo `bm`,
  fyzické karty v rámu `bench [add|remove]` (CGA-1V bez portů) a `dpi restart`. Popis
  `..\SAPI_DPI-firmware\docs\funkce\konzole.md`.
- 2026-10-16 noc: telnet konzole (`telnet dpi`, port 23) a web `http://dpi/` s JSON API, volitelné heslo
  `[web] password` v `/DPI/SECRET.INI`. Popis `..\SAPI_DPI-firmware\docs\funkce\web.md`. Po pádu firmwaru drží
  Windows USB port v chybě: znovu připojit kabel, nahrávat přes Debug Probe.
- 2026-10-16 noc: obrázek celé karty `docs/DPI-1L_karta.png` (`tools/render_card.py`: VRML modely FRB, microSD
  a tlačítka do kopie desky, render kicad-cli, FRB dolů) a ikona `docs/DPI-1L_ikona.svg` (logo webu DPI). Web má
  barevnou konzoli a rám jako čelní panely karet (jako SAPIemu). Zjištění: restart DPI smazal stav emulovaných karet
  (8255 IDE-1), CP/M pak visel; od 2026-10-17 vyřešeno ve firmwaru (`common/warm.c`).
- 2026-10-17: web má stránku Files (výpis a stažení souborů ze SD), `http://dpi.local/` (mDNS) funguje. Zásobník
  jádra 0 má 6 KB (jádro 1 ve spodní polovině scratch X), měřič v `dpi` (expert). Popis ve firmwaru
  `docs/funkce/web.md`.
- 2026-10-17: správce souborů na webu hotový (nahrání, mazání, přejmenování, složky, editor `DPI.INI`), dvě DPI
  se stejným jménem v síti se rozliší samy (`dpi-2`), README firmwaru se screenshoty webu (`docs/img/`).
- 2026-10-17: linky SAPI přes Wi-Fi (USB i telnet naráz, čeština UTF-8), stav emulovaných karet přežije restart
  DPI (snaha, jistý je reset SAPI), vypínání karet z webu (Disable/Enable), měření VSYS (bez USB 4,8–4,9 V),
  ECMON pro IDE-1 s PMD32-SD na IDE-1 (DPP-1 vypnutá). Podrobně `..\SAPI_DPI-firmware\CLAUDE.md`.
- 2026-10-17 večer: tiskárna LST: (ECMON `OUT 03h` na JPR-1V, DPI jen poslouchá): úlohy do `/PRINT` na SD a živě
  na TCP 9100 (`..\SAPI_DPI-firmware\docs\funkce\tiskarna.md`). V plánu: RAM disk v HEXu přes web a konzoli, MIKOS
  jen s JPR-1/1X/1S, joystick z Bluetooth gamepadu.
- 2026-10-17 večer: mapa paměti firmwaru (RAM 497 KB z 512 statických, halda 15 KB) a stažení a nahrání RAM disku
  na webu jako Intel HEX (emulovaný přímo, fyzický přes SD). Popis v repu firmwaru `docs/funkce/`.
- 2026-10-17 pozdě večer: CRC32 celého přenosu na webu, výsledky úloh RAM disku barevně a v logu. Fyzická ZRD-1V
  zpět v rámu (emulace `enable=0`), její obsah porovnaný se staršími obrazy: nic poškozené.
- 2026-10-17 noc: RMD-1 emulovaná (40h, 1 MB). SD karta SanDisk Ultra 32 GB potřetí zamrzla (napájení i signály
  v pořádku, karta nebudí MISO), v DPI je teď Patriot VX V30 16 GB. Podrobně firmware `docs/mereni.md`.
- 2026-10-17 noc: oprava příjmu DSM-1/DSP-1 (znak z PC po 35,8 min klidu čekal až 36 min, nejspíš „COM18 bez dat“),
  `rom.py` nejdřív nahraje a pak resetuje (/RTL CPU nedrží, jen pulz). Systém J. Bíby s RMD-1 jako C: běží.
- 2026-10-18: firmware 0.3.0, společný s kartou DPI-1 (`..\SAPI_DPI-1`, překlad `-DDPI_BOARD=DPI1`; DPI-1L zůstává
  výchozí). Pro DPI-1L: bus master ZRD-1V po relacích 512 B (Z80 stojí nejvýš 0,6 ms, dřív 4,6 ms a ztrácely se znaky
  DSM-1V), záloha zkusí dlouhý WAIT Repository znovu, `bus poke` až 64 bajtů. **0.3.0 na DPI-1L ověřená** 2026-10-18 v noci
  (DPI-1L zpět v rámu místo DPI-1): data přes všechny disky, RMD-1, DSP-1, tiskárna, ZRMD-1 po 512 B bez ztráty znaků,
  resety, nahrání. `DPI.INI` přepnutý na PMD32-SD na DPP-1 (ECMON v rámu je varianta DPP), původní varianta pro IDE-1
  je na SD jako `/DPI/DPI_IDE-PMD.INI`.
- 2026-10-18 noc: `bench check` (firmware po 0.3.0): DPI ověří, že karty z `[bench]` jsou v rámu (bus master, čtení
  s nabitou sběrnicí). Na DPI-1L: JPR-1V, ZRMD-1, DSM-1V ✓, paměťové karty nejde ověřit, **MPH-1V v rámu není**,
  z `[bench]` odebraná (Martin). Na webu fajfky pod kartami v rámu. Na DPI-1 ověří i paměťové karty (RAM-1V, AND-1V,
  CGA-1V), DPI-1L paměť nevidí. Teď je v rámu zase DPI-1 (DPI-1L venku).
- 2026-10-19 (firmware po 0.3.0, ověřeno na DPI-1, na DPI-1L 2026-10-20): protokol PMD32-SD v přerušení časovače,
  práce se SD v hlavní smyčce až po ACK (dřív „R/W err!“ v `DIR D:` při `bench check` nebo `ramdisk save`); sniffer
  se před startem jádra 1 vyprázdní (falešné „sniffer overflows 1“). **Na DPI-1L ověřeno 2026-10-20:** PMD32-SD v souběhu se zálohou ZRMD-1 bez „R/W err!“, `sniffer overflows 0`.
- 2026-10-19 odpoledne (ověřeno na DPI-1, na DPI-1L 2026-10-20): RAM podle karet (halda 32 KB, pool 216 KB na
  DPI-1L, `mem`), `card add/remove/list`, na webu Add a card a Remove. **Na DPI-1L ověřeno 2026-10-20** (`mem`, `card add/remove` i přes web, `DPI.INI` po odebrání bajt po bajtu stejný).
- 2026-10-19 večer (ověřeno na DPI-1, na DPI-1L 2026-10-20): dva kusy DPP-1, IDE-1, DSM-1 a RAM disků (na DPI-1L
  ze Z80: DPP-1 #2 30h, ZRD-1V #2 64h, RMD-1 #2 50h, IDE-1 #2 68h); studený
  start (DPI zapnutá se SAPI drží RDY, dokud karty neběží, pak reset; na DPI-1L RDY přímo z Pico (open-drain),
  **na Saleae ověřeno 2026-10-20**: WAIT od 66,5 ms po zapnutí, 1254 ms, pak reset). Jen DPI-1: FDC-1/MFC-1A s DMA a smazání podpisu ECMONu po zapnutí (`[bus] ecmon_menu`), DPI-1L
  bus master do paměti nemá, menu ECMONu se tam řídí obsahem RAM jako bez DPI.
- 2026-10-20 (na DPI-1L ověřeno týž večer regresí): oprava zámku mezi jádry `dpi_lock` (test and test-and-set; livelock na
  DPI-1 při PMD32 v přerušení a čtení DPP-1), MCP server `/mcp` (i DPI-1L, bez nástrojů paměti). `bench test` jen
  DPI-1 (ověřený tam na všech kartách). RAM disk zapisuje na SD z kopie (chyby CRC při Prince of Persia na DPI-1)
  a nejpozději 4 s po změně (`write_delay_ms`), počítadlo zápisů na kartu (`sd`). Na DPI-1L ověřeno týž večer.
- 2026-10-20 odpoledne: cache RAM disku vyhazuje napřed nezměněné bloky (i DPI-1L, ověřeno týž večer `RMDT W` 1 MB), KOI-8 v `bus dump`.
  Jen DPI-1 (bus master do paměti): stránka Memory, obraz AND-1V a CGA-1V, March C- a test paměti na Z80. Na
  DPI-1L vrací `/api/v1/mem` 501.
- 2026-10-20 večer: **web česky i anglicky** (podle prohlížeče nebo tlačítkem CZ / EN; i DPI-1L, stránka je
  společná, ověřeno na DPI-1). Jen DPI-1: lehký debugger (`debug`, stránka Debug: zastavení přes NMI, registry,
  body přerušení RST 30h, kroky); na DPI-1L stránka Debug jen řekne, že to umí DPI-1. Emulovaná RMD-1 (i DPI-1L)
  ověřená na DPI-1 se systémy ZPS-4 (CP/M R. Peřiny z RPD-1 a FDC-1, ELIS); MOR62Z dá konzoli na DSM-1 při /DCD.
- **2026-10-20 večer: regrese DPI-1L** s firmwarem po 0.3.0 (DPI-1L zase v rámu, DPI-1 venku): vše, co bylo na
  DPI-1L jen přeložené, prošlo naostro (PMD32-SD v přerušení i při souběhu s prací DPI na SD, RAM podle karet,
  RAM disk z kopie, RMD-1 1 MB, RPD-1, DSP-1, tiskárna, resety, nahrání za běhu, web, MCP, studený start
  s WAIT 1,2 s). Podrobně firmware `docs/mereni.md`. Potom číslo verze **0.4.0**, na DPI-1L nahrané a ověřené
  (REV „DPI-1L v0.4.0“, REVD `00 04 44 01`). Web a mDNS od 2026-10-20 **`http://dpi1l.local/`** (`DPI.INI`
  `[web] name=dpi1l`, dřív výchozí `dpi`; bez sekce `[web]` je jméno pořád `dpi`).
- 2026-11-18: **rev 1.2 vyrobená** (z Číny), první kus osazený (RP2350 A2) a ověřený na stole i v SAPI místo rev 1.1:
  push-push microSD, R2 drží /RES v 0, testy jako na rev 1.1. Na stole R2 spouštěl falešné hlídání zapnutí každé 3 s,
  opraveno ve firmwaru (`fbf1474`). Podrobně firmware `docs/mereni.md`.
- 2026-11-18 (firmware po 0.5.3, nevydáno): hlídání spojení Wi-Fi (rev 1.2 přes noc nedostupná, UniFi: připojená),
  log s datem, jména souborů vydání `SAPI_DPI-1L_v<verze>.uf2`; soubory po síti: na webu výběr, přesun, kopie,
  prohlížeč a adresář CP/M obrazů, **FTP server** (z Unicardu mk4). Podrobně firmware `docs/funkce/ftp.md`, `web.md`.
- 2026-11-30: README s tabulkou součástek a XLSX pro Mouser BOM Tool ze skriptu (kamarádi s deskami). Díly DPI-1L i DPI-1
  ověřené na cz.mouser.com (Martinův Edge): DPI-1L vše skladem, asi 680 Kč za kartu. Martin chystá testovací SD karty,
  první veřejné vydání a přepnutí rep na public.
- 2026-12-03 (firmware po 0.5.3, nevydáno, ověřeno na DPI-1, pro DPI-1L jen přeložené): `bench check` ověří fyzickou
  ZRD-1V (256 čtení 60h v bráně při startu, za běhu jen na pokyn), popisky tlačítek na webu, FTP podle Unicardu (MLSD,
  MLST, MFMT, MDTM v UTC, obraz v použití jde stáhnout, RETR 1 MB/s), MCP nástroje pro soubory a `DPI.INI`. Vydání
  a public počkají na další změny ve firmwaru (Martin). DPI-1L rev 1.2 vypnutá, při zapnutí nahrát nový firmware.
- 2026-12-03 večer: `tools/sapisync.py` v repu firmwaru nastaví SAPIemu podle skutečného SAPI s DPI (karty, porty,
  ROM, na přání obrazy a obsah ZRD-1V) a pustí jeden program CP/M na železe i v emulátoru, obrazovky vedle sebe
  (`..\SAPI_DPI-firmware\docs\funkce\sapisync.md`). Na železe zatím jen DPI-1 (`bus run`); DPI-1L nemá bus master
  do paměti.
- 2026-12-04: firmware po síti (`..\SAPI_DPI-firmware\docs\funkce\aktualizace.md`): flash rozdělená na oddíly A a B
  po 1,5 MB a data 1 MB. Nový `.uf2` přes web, FTP nebo MCP jde do druhého oddílu a potvrdí se 3 s po startu, jinak
  se zavaděč vrátí ke starému. Ověřeno na DPI-1. DPI-1L a DPI-1S se musí jednou převést kabelem (tabulka oddílů),
  dokud se to nestane, `dpi update` odmítne.
- 2026-12-04 odpoledne: nouzová aktualizace ze SD přesunutá hned na start DPI (kontrola 28 ms); hlavní cesta je web
  (Martin). Co chybí k veřejnému vydání: firmware `docs/plan.md` bod 19 (DPI-1L do rámu: převod na oddíly a regrese,
  první nahrání přes BOOTSEL, tabulka oddílů `.uf2`, verze 0.6.0, README DPI-1L krok „nahrát firmware“).
  Týž den hotové (firmware `a9b0e4f`, ověřeno na DPI-1): víc sítí Wi-Fi (`ssid2` … `ssid8` v `SECRET.INI`, první, ke
  které se připojí), `SAPI_DPI_partitions.uf2` z překladu, `tools/release.py` (`.HEX` ke každému `.COM`), verze `DPI.COM`,
  úloha Flash a F5 ve VS Code do oddílu A. Vzorovou kartu chce Martin probrat podrobněji.
- 2026-12-04 večer (firmware `bbff82a` a dál, ověřeno na DPI-1): soubor nouzové aktualizace poslouží jednou (`.OLD`),
  `DPI INFO` ukazuje Wi-Fi (WIFIINFO B1h), opravy z nezávislé kontroly kódu (žádná aktualizace během zkoušky nového
  firmwaru, potvrzení v bráně studeného startu a opakované, `dpi restart` během aktualizace odmítnut, Wi-Fi kola),
  tlačítko Update firmware prošlo v Chrome bez okna. Zaseknutí PMD32-SD po dlouhém bloku se neopakuje. Návrh
  poznámek k vydání: firmware `docs/vydani-0.6.0.md`.
  Týž večer na DPI-1 přes USB (Martin zapojil kabel z Pico) ověřené první nahrání přes BOOTSEL: tabulka oddílů
  `SAPI_DPI_partitions.uf2`, disk `RP2350` zůstane, pak firmware `.uf2` (zapsán do B, naběhl); další BOOTSEL a `picotool
  load -x -f` jdou do oddílu, ve kterém neběží. DPI-1 má taky čip RP2350 A2 (Martin), chyba E10 je tím pokrytá.
  Zbývá DPI-1L v rámu: převod na oddíly a regrese (Martin: později večer nebo 5. 12.).
- 2026-12-05: DPI-1L v rámu (jako DPI-1: JPR-1V, RAM-1V, CGA-1V, AND-1V, ZRMD-1, MPH-1V), USB z Pico do PC (COM22
  konzole, COM23 DSM-1V linka A = konzole CP/M). Převedená na oddíly přes BOOTSEL, regrese bez Wi-Fi (aktualizace ze
  SD a z konzole, studený start, `bench check`, CP/M, `DPI INFO`), pak po síti (192.168.1.175, `dpi1l.local`;
  domácí Wi-Fi doplnil Martin přes `sd pc`). Nové ve firmwaru: Wi-Fi `ssid` a `ssid0`–`ssid9`, BOM v INI,
  `wifi add` / `wifi forget` jen na USB konzoli (heslo skrytě), ověřené na DPI-1L.
- **2026-12-05: firmware 0.6.0 vydaný** (první veřejné vydání, `github.com/mlukasek/SAPI_DPI-firmware/releases/tag/v0.6.0`),
  README DPI-1L s krokem nahrání přes BOOTSEL (tabulka oddílů, pak firmware). DPI-1L v rámu běží s 0.6.0. Repa SAPI_DPI-1,
  SAPI_DPI-1L a SAPI_DPI-firmware jsou **veřejná od 2026-12-05**, `unicard-mk3b` soukromé. Spolupracovníci (dva
  kamarádi) odebraní 2026-12-05 (osobní účet GitHubu nedovolí jen čtení), repa čtou jako veřejná.
- 2026-12-05: **historie repa firmwaru přepsaná** (jména domácích sítí Wi-Fi pryč před zveřejněním): na jiném počítači
  `..\SAPI_DPI-firmware` znovu naklonovat, ne `git pull`. README firmwaru rozdělené do `docs/` (funkce, první
  spuštění, stavba, historie), na vzorové kartě ukázkový `/DPI/SECRET.INI` (MojeSit / MojeHeslo).
- 2026-12-05 večer: v rámu zase **DPI-1** (DPI-1L venku), převedená celá na 0.6.0 (firmware po síti, SD karta,
  RAM disk A:). Podrobně firmware `docs/mereni.md`.
- 2026-12-05 pozdě večer: **firmware 0.6.1 vydaný** (oprava nahrávání přes web: náhodné 413 po ztraceném prvním paketu),
  README DPI-1L odkazuje na poslední vydání (jména souborů bez čísla verze). DPI-1 v rámu běží s 0.6.1.
- 2026-12-27: **firmware 0.6.2 vydaný** (web: oko u obrazů a disk IDE na stránce Disky a kazeta, adresáře CP/M slotů IDE,
  Zkontrolovat na GitHubu). Na DPI-1 v rámu běží, pro DPI-1L jen přeložený. Podrobně firmware `docs/mereni.md`.
- 2026-12-27 večer: firmware po 0.6.2 (vysvětlivky k volbám linky, oprava prohlížeče obrazu ve Firefoxu) na DPI-1
  v rámu, **vydání 0.6.3 počká na pokyn** (Martin ještě zkouší a píše o kartě článek na blog).
- 2026-12-27 pozdě večer: firmware po 0.6.2 na DPI-1 má navíc opravu Wi-Fi bez adresy z DHCP (týká se i DPI-1L, tam jen
  přeložené), PNG z terminálu a opravu stránky Ladění. SD karta v DPI-1 má vadné místo, čeká na výměnu (firmware
  `docs/mereni.md`).
- Push na GitHub jen na výslovný pokyn autora.

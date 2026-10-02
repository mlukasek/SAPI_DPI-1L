# SAPI_DPI-1L – kontext projektu

Light verze karty **DPI-1** pro SAPI-1 (sběrnice ARB-1C, CPU deska JPR-1V se Z80): **Raspberry Pi Pico 2 W**
přímo na sběrnici, bez logických obvodů (jako MZPico-800-Frugal-Board), jen I/O porty.
Autor: Martin Lukášek (mlukasek, 8bity.cz). Komunikace s autorem **česky**.

## Kde co je

- Návrh, rozhodnutí, mapa GPIO, pravidla pro firmware, otevřené body: `docs/navrh.md`. **Začni tady.**
- Seznam desek SAPI-1 emulovatelných na DPI-1L: `docs/emulace_desek.md`.
- Rešerše (pinout FRB, formát karty, mapa I/O): `docs/podklady.md` (kopie z DPI-1).
- Plná verze `..\SAPI_DPI-1`: KiCad 10 projekt, knihovna `lib/` (SAPI_Bus_62, FRB_TY5176211_SAPI) a generační skripty
  `tools/`, které jde převzít. Jinak ji ber jako referenci.

## Preference autora (dodržovat)

- Formát 150 × 140 mm, THT, DIL (SAPI styl). SMD jen microSD.
- **Výrobní data (gerbery, zip) negenerovat a negit-pushovat, dokud to autor výslovně neřekne.**
  Lokální commity jsou v pořádku.
- Důležité poznatky zapisovat do `docs/` (na projektu se pracuje z více počítačů).
- Česky správně: „routovat, naroutovat, přeroutovat“ (bez háčku nad r).
- Ptát se na cokoli nejasného. Doporučení dávat jako první možnost.

## Stav

- 2026-10-01: návrh a rozhodnutí v `docs/navrh.md`. **HW rev 1.0 hotový:** schéma a DPS (ERC/DRC bez chyb),
  naroutováno Freeroutingem. Výrobní data v `production/` vygenerovaná 2026-10-01 na pokyn autora
  (gerber zip JLCPCB, BOM Mouser, STEP). Push jen na výslovný pokyn.
- 2026-10-02: **rev 1.1** – propojky JP1/JP2: režim INT (/INT0, /INTA) nebo BM (částečný bus master /HOLD, /HLDA pro I/O
  cykly, např. přístup k ZRMD-1). Rev 1.0 objednána, rev 1.1 doobjednána. Pravidla pro firmware v `docs/navrh.md`.
- Úpravy dělat ručně v KiCadu. `tools/build_pcb.sh` desku přegeneruje a ruční změny ztratí (viz `tools/README.md`).
- Další krok: firmware (společný s DPI-1, typ desky se volí při překladu), společné portové rozhraní pro Z80.

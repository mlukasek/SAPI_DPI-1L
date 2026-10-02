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
- 2026-10-02: součástky objednány u Mouseru (sada DPI-1 + DPI-1L), BOM odpovídá objednaným dílům. Chybí konektory FRB.
- Úpravy dělat ručně v KiCadu. `tools/build_pcb.sh` desku přegeneruje a ruční změny ztratí (viz `tools/README.md`).
- Další krok: osazení a oživení (postup v `docs/SOUHRN.md`), pak firmware (kam s ním, není rozhodnuto, viz SOUHRN).
- Push na GitHub jen na výslovný pokyn autora.

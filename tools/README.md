# Pomocné skripty (DPI-1L, převzato z DPI-1)

Schéma a DPS DPI-1L rev 1.0 byly vygenerovány skripty. Schéma `gen_sch.py` drží aktuální (rev 1.2), jeho spuštění
dá stejný soubor. **Deska se upravuje přímo v KiCadu:** `gen_pcb.py` a `build_pcb.sh` dělají dvouvrstvou desku
rev 1.0/1.1 a přepíšou ruční změny. Rev 1.2 vznikla z rev 1.1 skriptem `rev12_pcb.py`.

| Skript | Spouštět | Účel |
|---|---|---|
| `gen_sch.py` | `python tools/gen_sch.py` | Schéma `DPI-1L.kicad_sch` z popisu zapojení (netlist v kódu) |
| `gen_pcb.py` | `"C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py` | DPS: obrys s výřezem pro anténu, rozmístění, sítě |
| `route.py` | KiCad python: `route.py export x.dsn` / `route.py import x.ses` | Export pro Freerouting, import výsledku, GND polygony |
| `silk.py` | KiCad python | Úklid referencí na potisku |
| `rules.py` | – | Netclassy a pravidla DRC |
| `gen_bom.py` | `python tools/gen_bom.py` | BOM pro Mouser `production/DPI-1L_BOM_Mouser.csv` a `.xlsx` a tabulka součástek v `README.md` |
| `xlsx.py` | (modul) | zápis jednoduchého XLSX bez dalších knihoven, pro `gen_bom.py`; stejná data dají stejný soubor |
| `rev12_pcb.py` | KiCad python, `--dry` jen vypíše vývody slotu | Rev 1.1 → 1.2 na hotové desce (4 vrstvy, slot push-push, R2, bez přeroutování; popis v `docs/navrh.md`). Na desce rev 1.2 už nic neudělá. V pcbnew 10.0.8 mazat `BOARD.Delete`, ne `Remove` (po `Remove` vrací vazby objekty bez typu). |
| `build_pcb.sh` | viz níže | Celé přegenerování DPS: rozmístění, Freerouting, GND, potisk, DRC (**přepíše ruční změny**) |
| `sexpr.py` | – | Parser S-výrazů KiCad |
| `render_card.py` | `python tools/render_card.py` (Pillow) | Obrázky do `docs/`: celá karta `DPI-1L_karta.png` konektorem FRB dolů a 3D náhledy (`_top`, `_bottom`, `_3d`, `_3d_bottom`). Do **kopie** desky v dočasné složce doplní jednoduché 3D modely (VRML) konektoru FRB a tlačítek, které v KiCadu 10 chybí, kartu ve slotu microSD a pouzdra DIP do patic; `DPI-1L.kicad_pcb` nemění |

Ikona karty pro web DPI je `docs/DPI-1L_ikona.svg`: kreslená ručně podle `DPI-1L_karta.png`, díly zvětšené, aby byla
čitelná i ve 32 px. Ve firmwaru je vložená do `firmware/web/index.html` (logo a ikona záložky).

Knihovna `lib/` je zkopírovaná z DPI-1 (generátor `gen_lib.py` zůstal tam).

Přegenerování DPS (Git Bash), Freerouting 2.4.1 potřebuje Javu 25 (např. přenosná Temurin JRE):

```sh
JAVA=.../jdk-25.../bin/java.exe FREEROUTING=.../freerouting-2.4.1.jar TMP=/tmp sh tools/build_pcb.sh
```

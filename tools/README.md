# Pomocné skripty (generování DPI-1L rev 1.0, převzato z DPI-1)

Schéma a DPS DPI-1L rev 1.0 byly vygenerovány skripty. **Další úpravy už se dělají přímo v KiCadu.**
Opětovné spuštění skriptů přepíše ruční změny.

| Skript | Spouštět | Účel |
|---|---|---|
| `gen_sch.py` | `python tools/gen_sch.py` | Schéma `DPI-1L.kicad_sch` z popisu zapojení (netlist v kódu) |
| `gen_pcb.py` | `"C:/Program Files/KiCad/10.0/bin/python.exe" tools/gen_pcb.py` | DPS: obrys s výřezem pro anténu, rozmístění, sítě |
| `route.py` | KiCad python: `route.py export x.dsn` / `route.py import x.ses` | Export pro Freerouting, import výsledku, GND polygony |
| `silk.py` | KiCad python | Úklid referencí na potisku |
| `rules.py` | – | Netclassy a pravidla DRC |
| `gen_bom.py` | `python tools/gen_bom.py` | BOM pro Mouser `production/DPI-1L_BOM_Mouser.csv` |
| `build_pcb.sh` | viz níže | Celé přegenerování DPS: rozmístění, Freerouting, GND, potisk, DRC (**přepíše ruční změny**) |
| `sexpr.py` | – | Parser S-výrazů KiCad |
| `render_card.py` | `python tools/render_card.py` (Pillow) | Obrázek celé karty `docs/DPI-1L_karta.png`, konektorem FRB dolů. Doplní jednoduché 3D modely (VRML) FRB, slotu microSD a tlačítka, které v KiCadu 10 chybí, do **kopie** desky v dočasné složce; `DPI-1L.kicad_pcb` nemění |

Ikona karty pro web DPI je `docs/DPI-1L_ikona.svg`: kreslená ručně podle `DPI-1L_karta.png`, díly zvětšené, aby byla
čitelná i ve 32 px. Ve firmwaru je vložená do `firmware/web/index.html` (logo a ikona záložky).

Knihovna `lib/` je zkopírovaná z DPI-1 (generátor `gen_lib.py` zůstal tam).

Přegenerování DPS (Git Bash), Freerouting 2.4.1 potřebuje Javu 25 (např. přenosná Temurin JRE):

```sh
JAVA=.../jdk-25.../bin/java.exe FREEROUTING=.../freerouting-2.4.1.jar TMP=/tmp sh tools/build_pcb.sh
```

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

Knihovna `lib/` je zkopírovaná z DPI-1 (generátor `gen_lib.py` zůstal tam).

Přegenerování DPS (Git Bash), Freerouting 2.4.1 potřebuje Javu 25 (např. přenosná Temurin JRE):

```sh
JAVA=.../jdk-25.../bin/java.exe FREEROUTING=.../freerouting-2.4.1.jar TMP=/tmp sh tools/build_pcb.sh
```

# Renombrador Masivo de Archivos (Bulk File Renamer)

Herramienta de línea de comandos (CLI) en Python para renombrar archivos en masa en cualquier carpeta del sistema, diseñada aplicando principios **SOLID** y buenas prácticas de Python.

## Características
- **Reglas combinables:**
    - Reemplazo de texto (`--replace`).
    - Numeración secuencial con relleno de ceros (`--number`).
    - Fecha de creación del archivo (`--date`).
- **Modo simulación (`--dry-run`):** previsualiza todos los cambios antes de modificar ningún archivo.
- **Control de seguridad:** validación de rutas, detección previa de colisiones de nombres y manejo de errores con 'logging'.
- **Filtros:** por extensión (`--ext`) y busqueda recursiva en subcarpetas (`--recursive`).
- **Deshacer cambios (--undo):** guarda un historial del último renombrado en JSON para revertirlo de forma segura.

## Arquitectura (SOLID)
- `src/rules.py`: contrato abstracto `RenameRule` (`ABC`) y reglas independientes (*Open/Closed* y *Liskov*).
- `src/core.py`: motor `BulkRenamer` desacoplado de las reglas concretas (*Single Responsability* y *Dependency Inversion*).
- `src/main.py`: interfaz CLI con `argparse` y configuración de `logging`.
-`src/history.py`: persistencia del historial en JSON para la opción `--undo`.
- `tests/`: pruebas unitarias y de integración con `pytest` y `tmp_path`.

## Instalación
```powershell
git clone https://github.com/BegoGarciaNavarrete/bulk-file-renamer.git
cd bulk-file-renamer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

## Ejemplos de uso
Ver ayuda completa:
```powershell
bulk-renamer --help
```
![Ejemplo de salida help](assets/help.png)

Simular renombrado con fecha y numeración:
```powershell
bulk-renamer "C:\ruta\a\tu\carpeta" --date --number --dry-run
```
![Ejemplo de salida dry-run](assets/dry-run.png)

Renombrar realmente solo archivos `.jpg` reemplazando espacios por guiones bajos:
```powershell
bulk-renamer "C:\ruta\a\tu\carpeta" --ext .jpg --replace " " "_"
```
![Ejemplo de salida ext](assets/ext.png)

Deshacer el último renombrado en una carpeta:
```powershell
bulk-renamer "C:\ruta\a\tu\carpeta" --undo
```
![Ejemplo de salida ext](assets/undo.png)

## Ejecutar test
```powershell
pytest
```
![Ejemplo de salida tests](assets/tests.png)
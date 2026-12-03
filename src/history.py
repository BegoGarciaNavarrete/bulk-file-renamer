import json
from collections.abc import Sequence
from pathlib import Path

from src.core import RenamePlan

HISTORY_FILENAME = ".bulk_renamer_history.json"

def save_history(directory: Path, plans: Sequence[RenamePlan]) -> Path:
    '''Guarda el historial del último renombrado en un archivo JSON'''
    history_path = directory / HISTORY_FILENAME
    data = [
        {"source": str(plan.source), "target": str(plan.target)}
        for plan in plans
    ]
    history_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return history_path

def load_undo_plans(directory: Path) -> list[RenamePlan]:
    '''Lee el historial y devuelve los planes invertidos para deshacer'''
    history_path = directory / HISTORY_FILENAME
    if not history_path.exists():
        raise FileNotFoundError(
            f"No hay historial de renombrado en: {directory}"
        )

    data = json.loads(history_path.read_text(encoding="utf-8"))
    #Invertimos el target actual vuelve a su source original
    return[
        RenamePlan(source=Path(item["target"]), target=Path(item["source"]))
        for item in reversed(data)
    ]

def clear_history(directory: Path) -> None:
    '''Elimina el archivo de historial tras completar deshacer'''
    history_path = directory / HISTORY_FILENAME
    if history_path.exists():
        history_path.unlink()



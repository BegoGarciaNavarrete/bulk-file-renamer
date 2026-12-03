from pathlib import Path
import pytest

from src.core import BulkRenamer
from src.history import clear_history, load_undo_plans, save_history
from src.rules import SequentialNumberRule

def test_save_and_undo_restores_original_names(tmp_path: Path) -> None:
    file_a = tmp_path / "a.txt"
    file_b = tmp_path / "b.txt"
    file_a.write_text("1")
    file_b.write_text("2")

    renamer = BulkRenamer(rules=[SequentialNumberRule(start=1, padding=3)])
    plans = renamer.plan(tmp_path)
    executed = renamer.execute(plans, dry_run=False)
    save_history(tmp_path, executed)

    assert (tmp_path / "001_a.txt").exists()
    assert (tmp_path / "002_b.txt").exists()

    undo_plans = load_undo_plans(tmp_path)
    BulkRenamer(rules=[]).execute(undo_plans, dry_run=False)
    clear_history(tmp_path)

    assert file_a.exists()
    assert file_b.exists()

def test_load_undo_plans_raises_when_missing(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_undo_plans(tmp_path)

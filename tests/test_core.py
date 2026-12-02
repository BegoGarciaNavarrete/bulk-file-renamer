from pathlib import Path
import pytest

from src.core import BulkRenamer
from src.rules import CreationDateRule, ReplaceRule, SequentialNumberRule


def test_dry_run_does_not_rename_files(tmp_path: Path) -> None:
    file_a = tmp_path / "foto 1.txt"
    file_a.write_text("contenido")

    renamer = BulkRenamer(rules=[ReplaceRule(old="", new="_")])
    plans = renamer.plan(tmp_path)
    renamer.execute(plans, dry_run=True)

    assert file_a.exists()
    assert not (tmp_path / "foto_1.txt").exists()

def test_execute_renames_only_matching_extensions(tmp_path: Path) -> None:
    txt_file = tmp_path / "nota.txt"
    pdf_file = tmp_path / "doc.pdf"
    txt_file.write_text("a")
    pdf_file.write_text("b")

    renamer = BulkRenamer(
        rules=[SequentialNumberRule(start=1, padding=3, replace_stem=False)],
        extensions={".txt"},
    )
    plans = renamer.plan(tmp_path)
    executed = renamer.execute(plans, dry_run=False)

    assert len(executed) == 1
    assert (tmp_path / "001_nota.txt").exists()
    assert pdf_file.exists()

def test_plan_raises_on_collision(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("1")
    (tmp_path / "b.txt").write_text("2")

    # Ambos archivos creados el mismo día chocarán al usar solo la fecha
    renamer = BulkRenamer(rules=[CreationDateRule(replace_stem=True)])

    with pytest.raises(ValueError):
        renamer.plan(tmp_path)

def test_plan_raises_when_directory_missing(tmp_path: Path) -> None:
    renamer = BulkRenamer(rules=[ReplaceRule(old=" ", new="_")])

    with pytest.raises(FileNotFoundError):
        renamer.plan(tmp_path / "carpeta_inexistente")
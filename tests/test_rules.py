from pathlib import Path
from src.rules import CreationDateRule, ReplaceRule, RenameContext, SequentialNumberRule


def test_replace_rule_changes_spaces() -> None:
    rule = ReplaceRule(old=" ", new="_")
    ctx = RenameContext(stem="mi foto de verano", original_path=Path("mi foto de verano.jpg"))

    assert rule.apply(ctx) == "mi_foto_de_verano"

def test_sequencial_number_rule_adds_padded_prefix() -> None:
    rule = SequentialNumberRule(start=1, padding=3, separator="_", replace_stem=False)
    ctx = RenameContext(stem="foto", original_path=Path("foto.jpg"), index=0)

    assert rule.apply(ctx) == "001_foto"

def test_sequencial_number_rule_replaces_stem() -> None:
    rule = SequentialNumberRule(start=1, padding=3, replace_stem=True)
    ctx = RenameContext(stem="foto", original_path=Path("foto.jpg"), index=4)

    assert rule.apply(ctx) == "005"

def test_creation_date_rule_uses_file_timestamp(tmp_path: Path) -> None:
    file = tmp_path / "nota.txt"
    file.write_text("hola")

    rule = CreationDateRule(date_format="%Y-%m-%d", replace_stem=True)
    ctx = RenameContext(stem="nota", original_path=file)

    result = rule.apply(ctx)
    assert len(result) == 10 
    assert result.count("-") == 2

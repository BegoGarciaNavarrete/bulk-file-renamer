import argparse
import logging
from pathlib import Path

from src.core import BulkRenamer
from src.rules import CreationDateRule, RenameRule, ReplaceRule, SequentialNumberRule
from src.history import clear_history, load_undo_plans, save_history


def configure_logging() -> None:
    '''Configura el formato de los mesanjes de log en consola'''
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

def parse_args() -> argparse.Namespace:
    ''''Define y lee los argumentos pasados por línea de comandos'''
    parser = argparse.ArgumentParser(
        description="Renombrador masivo de archivos en cualquier carpeta."
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Ruta de la carpeta que contiene los archivos a renombrar."
    )
    parser.add_argument(
        "--ext",
        nargs="+",
        default=None,
        help="Extensiones a filtrar (ej: --ext .jpg .png)."
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Incluir archivos dentro de subcarpetas.",
    )
    parser.add_argument(
        "--replace",
        nargs=2,
        metavar=("OLD", "NEW"),
        help="Reemplaza texto en el nombre (ej: --replace ' ' '_').",
    )
    parser.add_argument(
        "--date",
        action="store_true",
        help="Añade la fecha de creación al nombre.",
    )
    parser.add_argument(
        "--number",
        action="store_true",
        help="Añade numeración secuencial al nombre.",
    )
    parser.add_argument(
        "--replace-stem",
        action="store_true",
        help="Si se usa con --date o --number, reemplaza el nombre original.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula el renombrado sin modificar archivos reales.",
    )
    parser.add_argument(
        "--undo",
        action="store_true",
        help="Deshace el último renombrado realizado en la carpeta.",
    )
    return parser.parse_args()

def build_rules(args: argparse.Namespace) -> list[RenameRule]:
    '''Construye la lista de reglas según las opciones elegidas por el usuario'''
    rules: list[RenameRule] = []

    if args.replace:
        old, new = args.replace
        rules.append(ReplaceRule(old=old, new=new))

    if args.date:
        rules.append(CreationDateRule(replace_stem=args.replace_stem))

    if args.number:
        rules.append(
            SequentialNumberRule(
                replace_stem=args.replace_stem and not args.date
            )
        )

    return rules

def main() -> None:
    '''Punto de entrada principal del programa'''
    configure_logging()
    args = parse_args()

    if args.undo:
        try:
            plans = load_undo_plans(args.directory)
        except FileNotFoundError as exc:
            logging.error("%s", exc)
            return

        print("\nVista previa de restauración (--undo):")
        for plan in plans:
            print(f"{plan.source.name} -> {plan.target.name}")
        print()

        executed = BulkRenamer(rules=[]).execute(plans, dry_run=args.dry_run)
        if not args.dry_run:
            clear_history(args.directory)
            logging.info("Deshacer completado. Archivos restaurados: %d", len(executed))
        return
    
    rules = build_rules(args)

    if not rules:
        logging.warning("Debes indicar al menos una regla (--replace, --date, --number o --undo).")
        return

    extensions = set(args.ext) if args.ext else None
    renamer = BulkRenamer(
        rules=rules,
        extensions=extensions,
        recursive=args.recursive,
    )

    try:
        plans = renamer.plan(args.directory)
    except (FileNotFoundError, NotADirectoryError, ValueError, FileExistsError) as exc:
        logging.error("%s", exc)
        return

    if not plans:
        logging.info("No se encontraron archivos que coincidan en la carpeta.")
        return

    print("\nVista previa de cambios:")
    for plan in plans:
        print(f"{plan.source.name} -> {plan.target.name}")
    print()

    executed = renamer.execute(plans, dry_run=args.dry_run)
    if not args.dry_run and executed:
        save_history(args.directory, executed)
        logging.info("Proceso completado. Archivos renombrados: %d", len(executed))


if __name__ == "__main__":
    main()
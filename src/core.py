from dataclasses import dataclass
from pathlib import Path
from src.rules import RenameContext, RenameRule
from collections.abc import Sequence
import logging

logger = logging.getLogger(__name__)

@dataclass(frozen=True)
class RenamePlan:
    '''Representa la operación pendiente de renombrar un archivo'''
    source: Path
    target: Path

class BulkRenamer:
    '''Motor encargado de planificar y ejecutar el renombrado masivo'''

    def __init__(
        self,
        rules: Sequence[RenameRule],
        extensions: set[str] | None = None,
        recursive: bool = False,
) -> None:
        self.rules = list(rules)
        self.extensions = (
            {ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extensions}
            if extensions
            else None
        )
        self.recursive = recursive

    def _get_files(self, directory: Path) -> list[Path]:
        '''Valida la carpeta y devuelve los archivos filtrados y ordenados'''
        if not directory.exists():
            raise FileNotFoundError(f"La carpeta no existe: {directory}")
        if not directory.is_dir():
            raise NotADirectoryError(f"La ruta no es una carpeta: {directory}")

        candidates = directory.rglob("*") if self.recursive else directory.iterdir()

        files = [
            path
            for path in candidates
            if path.is_file()
            and path.name != ".bulk_renamer_history.json"
            and (self.extensions is None or path.suffix.lower() in self.extensions)
        ]
        return sorted(files)

    def plan(self, directory: Path) -> list[RenamePlan]:
        '''Calcula los nuevos nombres aplicando todas las reglas sin tocar el disco'''
        files = self._get_files(directory)
        plans: list[RenamePlan] = []

        for index, file in enumerate(files):
            current_stem = file.stem
            for rule in self.rules:
                context = RenameContext(
                    stem = current_stem,
                    original_path = file,
                    index = index,
                )
                current_stem = rule.apply(context)

            target = file.with_name(f"{current_stem}{file.suffix}")
            plans.append(RenamePlan(source = file, target = target))

        self._validate_no_collisions(plans)
        return plans

    def _validate_no_collisions(self, plans: list[RenamePlan]) -> None:
        '''Comprueba que no haya nombres duplicados ni sobreescrituras accidentales'''
        seen_targets: set[Path] = set()
        sources = {plan.source for plan in plans}

        for plan in plans:
            if plan.target in seen_targets:
                raise ValueError(f"Colisión detectada: varios archivos tendrían el nombre {plan.target.name}")
            seen_targets.add(plan.target)

            if plan.target != plan.source and plan.target.exists() and plan.target not in sources:
                raise FileExistsError(f"Ya existe un archivo llamado {plan.target.name} en la carpeta")

    def execute(
            self,
            plans: Sequence[RenamePlan],
            dry_run: bool = True,
    ) -> list[RenamePlan]:
        '''Aplica los cambios en disco (O solo simula si dry_run = True)'''
        if dry_run:
            logger.info("Modo de simulación activo: no se modificará ningún archivo")
            return list(plans)

        executed: list[RenamePlan] = []
        for plan in plans:
            if plan.source == plan.target:
                continue

            try:
                plan.source.rename(plan.target)
                logger.info("Renombrado: %s -> %s", plan.source.name, plan.target.name)
                executed.append(plan)
            except (PermissionError, OSError) as exc:
                logger.error("No se pudo renombrar %s: %s", plan.source.name, exc)

        return executed
                
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

@dataclass(frozen=True)
class RenameContext:
    '''Agrupa los datos disponibles para calcular el nuevo nombre'''
    stem: str
    original_path: Path
    index: int = 0

class RenameRule(ABC):
    '''Contrato base que deben cumplir todas las reglas de renombrado'''

    @abstractmethod
    def apply(self, context: RenameContext) -> str:
        '''Recibe el contexto actual y devuelve el nuevo "stem" (sin extensión)'''
    ...


@dataclass
class ReplaceRule(RenameRule):
    '''Reemplaza el texto dentro del nombre del archivo'''
    old: str
    new: str

    def apply(self, context: RenameContext) -> str:
        if not self.old:
            return context.stem
        return context.stem.replace(self.old, self.new)


@dataclass
class SequentialNumberRule(RenameRule):
    '''Añade o reemplaza el texto por números'''
    start: int = 1
    padding: int = 3
    separator: str = "_"
    replace_stem: bool = False

    def apply(self, context: RenameContext) -> str:
        number = self.start + context.index
        formatted_number = f"{number:0{self.padding}d}"

        if self.replace_stem:
            return formatted_number
        return f"{formatted_number}{self.separator}{context.stem}"


@dataclass
class CreationDateRule(RenameRule):
    '''Añade o reemplaza el texto por la fecha de creación del archivo'''
    date_format: str = "%Y-%m-%d"
    separator: str = "-"
    replace_stem: bool = False

    def apply(self, context: RenameContext) -> str:
        timestamp = context.original_path.stat().st_ctime
        date_str = datetime.fromtimestamp(timestamp).strftime(self.date_format)

        if self.replace_stem:
            return date_str
        return f"{context.stem}{self.separator}{date_str}"
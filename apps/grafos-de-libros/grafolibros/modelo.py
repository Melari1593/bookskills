"""Estructura intermedia de un libro leído, común a todos los formatos."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Seccion:
    titulo: str
    texto: str
    pagina: Optional[int] = None


@dataclass
class Capitulo:
    titulo: str
    texto: str
    pagina: Optional[int] = None
    parte: Optional[str] = None          # nombre de la parte o bloque, si el libro la tiene
    secciones: List[Seccion] = field(default_factory=list)


@dataclass
class Libro:
    titulo: str
    autor: str
    ruta: str
    formato: str
    capitulos: List[Capitulo] = field(default_factory=list)
    idioma: str = "es"
    estructura: str = ""                  # cómo se detectaron los capítulos (para el registro)

    @property
    def texto(self) -> str:
        return "\n\n".join(c.texto for c in self.capitulos)

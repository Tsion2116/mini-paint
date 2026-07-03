"""shapes package — vector shape classes."""
from .base     import Shape
from .line     import Line
from .polyline import Polyline
from .polygon  import RegularPolygon

__all__ = ["Shape", "Line", "Polyline", "RegularPolygon"]

from math import sin, cos, pi

from .BaseObject import BaseObject
from ..Coord import Coord
from .Polygon import Polygon
from ..helper import *

class RegularPolygon(BaseObject):
    """
    A 2D regular polygon. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the 2D coordinate (x1, y1) of the polygon center, as well as the color,
    radius, number of sides, and amount of indentation for even-indexed vertices.
    All parameters have a default value, so you don't have to specify everything.

    `RegularPolygon` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()

        polygon = tc.RegularPolygon(
            canvas.width_center, canvas.height_center,
            radius = 30,
            color = (0, 255, 255),
        )
        polygon.set_sides(8)

        canvas.draw(polygon)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `radius: int | float = 10`
    - `sides: int = 3`
    - `indent: float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_radius(radius: int | float)`
    - `set_sides(sides: int)`
    - `set_indent(indent: float)`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0,
            radius: int | float = 10,
            sides: int = 3,
            indent: float = 0,
            color: tuple[int, int, int, int] = (0, 0, 0, 255)
    ):
        
        super().__init__()

        self.p1 = Coord(x1, y1)
        self.radius = radius
        self.color = color
        self.sides = clamp(sides, 1, 360)
        self.indent = indent

        self._build()

    def _build(self):
        self._empty()

        x1, y1 = round(self.p1)
        radius = self.radius
        color = self.color
        sides = self.sides
        indent = self.indent

        angle = 360 / sides

        square = Polygon(
            [
                (
                    radius * (1 - indent * (j % 2)) * sin(i / 180 * pi) + x1,
                    radius * (1 - indent * (j % 2)) * cos(i / 180 * pi) + y1
                )
                for j, i in enumerate(range_float(-180, 180, angle))
            ],
            color = color,
        )

        for pixel in square.data:
            self._add(pixel)

    def set_points(self, x1, y1):
        self.p1 = Coord(x1, y1)
        self._modified = True

    def set_radius(self, radius):
        self.radius = radius
        self._modified = True
    
    def set_sides(self, sides):
        self.sides = clamp(sides, 1, 360)
        self._modified = True

    def set_indent(self, indent):
        self.indent = indent
        self._modified = True
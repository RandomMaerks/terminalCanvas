from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Polygon(BaseObject):
    """
    A 2D polygon. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify all (2D) vertices of the polygon in a list, the order of which is
    incredibly important, as well as the color. All parameters have a default value,
    so you don't have to specify everything.

    The data type of each vertex must be iterable and ordered, and exactly two entries
    can exist per vertex corresponding to the x and y values. For example, `(2, 3)` (tuple)
    and `[-1, 2]` (list) are both accepted, but `{1, 0}` (set) is not.

    `Polygon` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(points)` where you have to pass in a list of vertices.

    NOTE: If a section of the polygon overlaps another, the overlapping part will be
    negated and empty. If three sections overlap each other, it will be filled again.
    
    Example:

    .. code-block:: python

        from math import sin, cos, radians
        import terminalCanvas as tc

        canvas = tc.TCanvas()

        r = 30
        points = [
            (
                r * sin(radians(i)) + canvas.width_center,
                r * cos(radians(i)) + canvas.height_center,
            )
            for i in range(-180, 180, 60)
        ]
        polygon = tc.Polygon(points)
        polygon.set_color((0, 255, 100))

        canvas.draw(polygon)
        canvas.show()
        canvas.end()

    Parameters:
    - `points: list = None`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `add_points(point: tuple[int | float, int | float])`
    - `set_points(points: list)`
    - `set_color(color: tuple[int, int, int, int])`
    """

    def __init__(
            self,
            points: list = None,
            color: tuple[int, int, int, int] = (0, 0, 0, 255)
    ) -> None:

        super().__init__()

        self.points = points if points is not None else []
        self.color = color
        self._build()

    def _build(self):
        self._empty()

        points = self.points
        color = self.color

        n = len(points)
        if n <= 1: return

        lines = {}

        for i in range(n):
            x1, y1 = round(Coord(*points[i]))
            x2, y2 = round(Coord(*points[i+1 if i < n-1 else 0]))
            
            if y2 < y1:
                x1, x2 = x2, x1
                y1, y2 = y2, y1

            x12 = interpolate(y1, x1, y2, x2)[:-1]
            for y in range(y1, y2):
                if y not in lines.keys():
                    lines[y] = list()
                lines[y].append(x12[y - y1])

        for y, all_x in lines.items():
            xs = min(all_x)
            xx = max(all_x)

            parity = -1
            for x in range(xs, xx + 1):
                if x in all_x and all_x.count(x) % 2 != 0:
                    parity = -parity
                if parity == 1 or x in all_x:
                    self._add([x, y, color])

    def add_point(self, point):
        self.points.append(point)
        self._modified = True

    def set_points(self, points):
        self.points = points
        self._modified = True

    def set_point(self, point, index):
        self.points[index] = point
        self._modified = True
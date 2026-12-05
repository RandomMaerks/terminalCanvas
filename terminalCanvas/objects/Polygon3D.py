from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Polygon3D(BaseObject):
    """
    A 3D polygon. Works with TCanvas and Camera, and can be displayed on TCanvasUI.

    NOTE: Polygon3D is only meant for internal use in Camera for triangle clipping.
    Drawing behaviour is quite ambiguous regardless of the fact that the polygon is planar.

    You can specify all (3D) vertices of the polygon in a list, the order of which is
    incredibly important, as well as the color. All parameters have a default value,
    so you don't have to specify everything.

    The data type of each vertex must be iterable and ordered, and exactly three entries
    can exist per vertex corresponding to the x and y values. For example, `(2, 3, 4)`
    (tuple) and `[-1, 2, -3]` (list) are both accepted, but `{1, 0, -1}` (set) is not.

    `Polygon3D` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(points)` where you have to pass in a list of vertices.

    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        camera = tc.Camera(3, 3, 3, -0.65, 2.35, 0)

        plane = tc.Polygon3D(
            [(1, 0, 1), (1, 0, -1), (-1, 0, -1), (-1, 0, 1)],
            color = (255, 255, 0)
        )

        canvas.draw(plane, camera)
        canvas.show()
        canvas.end()

    Parameters:
    - `points: list = None`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `add_points(point: tuple[int | float, int | float, int | float])`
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

        lines_x = {}
        lines_z = {}

        for i in range(n):
            x1, y1, z1 = round(Coord(*points[i]))
            x2, y2, z2 = round(Coord(*points[i+1 if i < n-1 else 0]))
            
            if y2 < y1:
                x1, x2 = x2, x1
                y1, y2 = y2, y1
                z1, z2 = z2, z1

            x12 = interpolate(y1, x1, y2, x2)[:-1]
            z12 = interpolate(y1, z1, y2, z2, round=False)[:-1]
            for y in range(y1, y2):
                if y not in lines_x.keys():
                    lines_x[y] = list()
                if y not in lines_z.keys():
                    lines_z[y] = list()

                lines_x[y].append(x12[y - y1])
                lines_z[y].append(z12[y - y1])

        for y in lines_x.keys():
            all_x = lines_x[y]
            all_z = lines_z[y]

            xs, xx = min(all_x), max(all_x)
            zs, zx = min(all_z), max(all_z)

            parity = -1

            zSegment = interpolate(xs, zs, xx, zx, round=False)
            for x in range(xs, xx + 1):
                z = zSegment[x - xs]    
                if x in all_x and all_x.count(x) % 2 != 0:
                    parity = -parity
                if parity == 1 or x in all_x:
                    self._add([x, y, color, z])

    def add_point(self, point):
        self.points.append(point)
        self._modified = True

    def set_points(self, points):
        self.points = points
        self._modified = True

    def set_point(self, point, index):
        self.points[index] = point
        self._modified = True
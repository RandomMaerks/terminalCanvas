from .BaseObject import BaseObject
from ..Coord import Coord

class Point3D(BaseObject):
    """
    A single point with 3D coordinates. Works with TCanvas and Camera, and can be displayed on TCanvasUI.

    You can specify the position of the point at (x1, y1, z1), as well as the color.
    All parameters have a default value, so you don't have to specify everything.

    `Point3D` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, z1)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        camera = tc.Camera(3, 3, 3, -0.65, 2.35, 0)
        point = tc.Point3D()

        dx = dy = dz = 0.05
        a = 8

        for y in tc.range_float(-1, 1, dy):
            for x in tc.range_float(-1, 1, dx):
                for z in tc.range_float(-1, 1, dz):
                    if x**a + y**a + z**a > 1: continue

                    cond1 = abs(x) - abs(y)
                    cond2 = abs(x) - abs(z)
                    cond3 = abs(y) - abs(z)
                    
                    if cond1 < 0 and cond3 >= 0:
                        point.set_color((255, 0, 0))
                    elif cond2 < 0 and cond3 < 0:
                        point.set_color((0, 255, 0))
                    elif cond1 >= 0 and cond2 >= 0:
                        point.set_color((0, 0, 255))

                    point.set_points(x, y, z)
                    canvas.draw(point, camera)
            canvas.show()
            
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1)`
    - `set_color(color: tuple[int, int, int, int])`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0, z1: float = 0,
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1, z1)
        self.color = color
        self._build()

    def _build(self):
        self._empty()

        x, y, z = round(self.p1)
        color = self.color
        self._add([x, y, color, z])

    def set_points(self, x1, y1, z1):
        self.p1 = Coord(x1, y1, z1)
        self._modified = True

    def __copy__(self):
        return Point3D(
            *self.p1,
            color = self.color
        )
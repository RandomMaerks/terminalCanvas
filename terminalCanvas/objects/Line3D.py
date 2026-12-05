from .BaseObject import BaseObject
from ..Coord import Coord

class Line3D(BaseObject):
    """
    A 3D line. Works with TCanvas and Camera, and can be displayed on TCanvasUI.

    You can specify the start (x1, y1, z1) and end (x2, y2, z2) points of the line,
    as well as the color. All parameters have a default value, so you don't have to
    specify everything.

    Unlike regular `Line`, `Line3D` does not have thickness.

    `Line3D` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, z1, x2, y2, z2)` which sets all the xyz values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        camera = tc.Camera(3, 3, 3, -0.65, 2.35, 0)

        x_axis = tc.Line3D(-1, 0, 0, 1, 0, 0, color=(255, 0, 0))
        y_axis = tc.Line3D(0, -1, 0, 0, 1, 0, color=(0, 255, 0))
        z_axis = tc.Line3D(0, 0, -1, 0, 0, 1, color=(0, 0, 255))

        canvas.draw(x_axis, camera)
        canvas.draw(y_axis, camera)
        canvas.draw(z_axis, camera)
        
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `z1: int | float = 0`
    - `x2: int | float = 0`
    - `y2: int | float = 0`
    - `z2: int | float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1, z1, x2, y2, z2)`
    - `set_color(color: tuple[int, int, int, int])`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0, z1: float = 0,
            x2: int | float = 0, y2: int | float = 0, z2: float = 0,
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1, z1)
        self.p2 = Coord(x2, y2, z2)
        self.color = color
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1, z1 = round(self.p1)
        x2, y2, z2 = round(self.p2)

        color = self.color
     
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        dz = abs(z2 - z1)

        dm = max(dx, dy, dz, 0.01)
        ex = ey = ez = dm/2

        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        sz = dz/dm if z1 < z2 else -dz/dm
        #sz = 1 if z1 < z2 else -1
        
        for _ in range(int(dm) + 1):
            self._add([x1, y1, color, z1])

            ex -= dx
            if ex < 0:
                ex += dm
                x1 += sx

            ey -= dy
            if ey < 0:
                ey += dm
                y1 += sy
            
            ez -= dz
            if ez < 0:
                ez += dm
                z1 += sz

    def set_points(self, x1, y1, z1, x2, y2, z2):
        self.p1 = Coord(x1, y1, z1)
        self.p2 = Coord(x2, y2, z2)
        self._modified = True

    def __copy__(self):
        return Line3D(
            *self.p1,
            *self.p2,
            color = self.color
        )
from .BaseObject import BaseObject
from ..Coord import Coord

class Point(BaseObject):
    """
    A single point with 2D coordinates. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the position of the point at (x1, y1), as well as the color.
    All parameters have a default value, so you don't have to specify everything.

    `Point` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        point = tc.Point(color=(200, 200, 200))

        x, y = 0, 0
        dx, dy = 1, 1

        while not canvas.key_pressed("ESC"):
            point.set_points(x, y)

            canvas.draw(point)
            canvas.show()

            if x < 0 or x > canvas.width - 1:
                dx = -dx
            if y < 0 or y > canvas.height - 1:
                dy = -dy

            x += dx
            y += dy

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
            x1: int | float = 0, y1: int | float = 0,
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.color = color
        self._build()

    def _build(self):
        self._empty()

        x, y = round(self.p1)
        color = self.color
        self._add([x, y, color])

    def set_points(self, x1, y1):
        self.p1 = Coord(x1, y1)
        self._modified = True

    def __copy__(self):
        return Point(
            *self.p1,
            color = self.color
        )
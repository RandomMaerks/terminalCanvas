from .BaseObject import BaseObject
from ..Coord import Coord

class Sprite(BaseObject):
    """
    A 2D sprite. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the 2D coordinate (x1, y1) of the sprite anchor point, as well as
    the sprite pixel data in the form of a list. All parameters have a default value,
    so you don't have to specify everything.

    The sprite pixel data should be a list of tuple, where each tuple contains, in order,
    the x value (int or float), the y value (int or float), and an RGB/RGBA color as a tuple.
    You can see the example below.

    `Sprite` also has `merge()` which allows adding the pixel data of another object,
    like a line or ellipse, to itself. Note that it must be a `BaseObject` subclass.
    For example:
    
    .. code-block:: python

        ellipse = tc.Ellipse(0, 0, 10, 10)
        sprite = tc.Sprite()
        sprite.merge(ellipse)

    `Sprite` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1)` which sets all the xy values at once.

    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()

        sprite_data = [
            (0, 0, (0, 0, 0)),
            (1, 0, (0, 0, 0)),
            (-1, 0, (0, 0, 0)),
            (0, 1, (0, 0, 0)),
            (0, -1, (0, 0, 0))
        ]
        sprite = tc.Sprite(canvas.width_center, canvas.height_center)
        sprite.set_sprite(sprite_data)

        canvas.draw(sprite)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_sprite(sprite: list)`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0,
            sprite: list = None
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.sprite = sprite if sprite is not None else []
        self._build()

    def _build(self):  
        self._empty()
              
        x1, y1 = round(self.p1)

        sprite = self.sprite
        if sprite is None: sprite = []

        xCurrent = x1

        for x, y, color, *_ in sprite:
            self._add([x + x1, y + y1, color])

    def set_points(self, x1, y1):
        self.p1 = Coord(x1, y1)
        self._modified = True

    def set_sprite(self, sprite):
        self.sprite = sprite
        self._modified = True

    def merge(self, other):
        x1, y1 = self.x1, self.y1
        for x, y, color, *_ in other.data:
            self.sprite.append([x + x1, y + y1, color])
        self._modified = True

    def __copy__(self):
        return Sprite(
            *self.p1,
            sprite = self.sprite
        )
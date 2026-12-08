from __future__ import annotations

from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Triangle(BaseObject):
    """
    A 2D triangle. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the xy coordinates of the 3 vertices of the triangle, as well as its
    color. All parameters have a default value, so you don't have to specify everything.

    `Triangle` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, x2, y2, x3, y3)` which sets all the xy values at once.

    You can also set a texture to your triangle with the `set_texture()` method. Keep in
    mind a few things:
    - First argument is always the texture, which is an instance of the `Texture` class.
      Create one first by using `texture = terminalCanvas.Texture("path/to/texture.png")`.
    - By default, the bottom-left triangle half of the texture will be mapped to your
      triangle. However, you can change the three anchor points of the texture.
        - For example, anchor_1 at (0.5, 0.5) will map (x1, y1) (first vertex of your
        triangle) to (0.5, 0.5) (center of your texture atlas).
    - Texture coordinate is always normalised, meaning its xy values always fall between
      0 and 1, where 0 is the minimum value and 1 being the maximum. Going outside this
      bound will result in an exception.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()

        triangle = tc.Triangle(
            canvas.width_center, 0,
            0, canvas.height - 1,
            canvas.width - 1, canvas.height - 1,
        )
        triangle.set_color((100, 150, 200))

        canvas.draw(triangle)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `x2: int | float = 0`
    - `y2: int | float = 0`
    - `x3: int | float = 0`
    - `y3: int | float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1, x2, y2, x3, y3)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_texture(
        texture: Texture,
        anchor_1: tuple[float, float] = (0, 0),
        anchor_2: tuple[float, float] = (0, 1),
        anchor_3: tuple[float, float] = (1, 1),
        )`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0,
            x2: int | float = 0, y2: int | float = 0,
            x3: int | float = 0, y3: int | float = 0,
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self.p3 = Coord(x3, y3)
        self.color = color
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1 = round(self.p1)
        x2, y2 = round(self.p2)
        x3, y3 = round(self.p3)

        color = self.color
        texture = getattr(self, "_texture", None)

        if y2 < y1:
            x1, x2 = x2, x1
            y1, y2 = y2, y1
        if y3 < y1:
            x1, x3 = x3, x1
            y1, y3 = y3, y1
        if y3 < y2:
            x2, x3 = x3, x2
            y2, y3 = y3, y2

        x12 = interpolate(y1, x1, y2, x2)
        x23 = interpolate(y2, x2, y3, x3)
        x13 = interpolate(y1, x1, y3, x3)

        x12.pop(-1)
        x123 = x12 + x23

        m = len(x123) // 2
        if x13[m] < x123[m]: x_left, x_right = x13, x123
        else: x_left, x_right = x123, x13

        for y in range(y1, y3 + 1):
            i = y - y1
            left = x_left[i]
            right = x_right[i]
            for x in range(left, right + 1):
                if texture is None:
                    self._add([x, y, color])
                else:
                    x_norm, y_norm = self._texture_mapping(x, y)
                    texture_color = texture.get_color_at(x_norm, y_norm)
                    self._add([x, y, texture_color])

    def set_points(self, x1, y1, x2, y2, x3, y3):
        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self.p3 = Coord(x3, y3)
        self._modified = True

    def set_texture(
            self,
            texture: Texture,
            anchor_1: tuple[float, float] = (0, 0),
            anchor_2: tuple[float, float] = (0, 1),
            anchor_3: tuple[float, float] = (1, 1),
    ):
        self._texture = texture

        self._screen_coords = [
            (self.p1.x, self.p1.y),
            (self.p2.x, self.p2.y),
            (self.p3.x, self.p3.y),
        ]
        self._texels_coords = [
            anchor_1,
            anchor_2,
            anchor_3
        ]

        self._texture_mapping = self._texture.get_texture_mapping(
            self._screen_coords,
            self._texels_coords,
        )

        self._modified = True

    def __copy__(self):
        new = Triangle(
            *self.p1,
            *self.p2,
            *self.p3,
            color = self.color,
        )
        if hasattr(self, "_texture"):
            new.set_texture(self._texture, *self._texels_coords)
        return new
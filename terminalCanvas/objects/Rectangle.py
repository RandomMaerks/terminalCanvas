from __future__ import annotations

from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Rectangle(BaseObject):
    """
    A 2D rectangle. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the top-left (x1, y1) and bottom-right coordinates (x2, y2) of the
    bounding box of the rectangle, as well as the drawing mode (either "solid" for filled
    rectangle, or "outline"), color, and border thickness. All parameters have a default
    value, so you don't have to specify everything.

    `Rectangle` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, x2, y2)` which sets all the xy values at once.

    You can also set a texture to your rectangle with the `set_texture()` method, albeit
    the drawing mode has to be "solid". Keep in mind a few things:
    - First argument is always the texture, which is an instance of the `Texture` class.
      Create one first by using `texture = terminalCanvas.Texture("path/to/texture.png")`.
    - By default, the whole texture will be mapped to the rectangle. However, you can
      change the two anchor points of the texture.
        - For example, anchor_1 at (0.5, 0.5) will map (x1, y1) (top-left of your rectangle)
          to (0.5, 0.5) (center of your texture atlas).
    - Texture coordinate is always normalised, meaning its xy values always fall between
      0 and 1, where 0 is the minimum value and 1 being the maximum. Going outside this
      bound will result in an exception.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()

        rect = tc.Rectangle(1, 1, canvas.width-2, canvas.height-2)
        rect.set_thickness(3)
        rect.set_mode("outline")

        canvas.draw(rect)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `x2: int | float = 0`
    - `y2: int | float = 0`
    - `mode: str = "solid"` (all accepted values: "solid", "outline")
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`
    - `thickness: int = 1`

    Public methods:
    - `set_points(x1, y1, x2, y2)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_mode(mode: str)`
    - `set_thickness(thickness: int)`
    - `set_texture(
        texture: Texture,
        anchor_1: tuple[float, float] = (0, 0),
        anchor_2: tuple[float, float] = (1, 1),
        )`
    """

    def __init__(
            self, 
            x1: int | float = 0, y1: int | float = 0, 
            x2: int | float = 0, y2: int | float = 0, 
            mode: str = "solid", 
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
            thickness: int = 1,
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self.color = color
        self.mode = mode
        self.thickness = clamp(thickness, 0, min(x2 - x1, y2 - y1))
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1 = round(self.p1)
        x2, y2 = round(self.p2)

        color = self.color
        mode = self.mode
        thickness = self.thickness
        texture = getattr(self, "_texture", None)

        if x1 > x2: x1, x2 = x2, x1
        if y1 > y2: y1, y2 = y2, y1
        
        if mode == "solid":
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    if texture is None:
                        self._add([x, y, color])
                    else:
                        x_norm, y_norm = self._texture_mapping(x, y)
                        texture_color = texture.get_color_at(x_norm, y_norm)
                        self._add([x, y, texture_color])

        elif mode == "outline":
            for t in range(thickness):
                for x in range(x1 + t, x2 - t + 1):
                    self._add([x, y1 + t, color])
                    self._add([x, y2 - t, color])

                for y in range(y1 + t + 1, y2 - t):
                    self._add([x1 + t, y, color])
                    self._add([x2 - t, y, color])

    def set_points(self, x1, y1, x2, y2):
        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self._modified = True

    def set_mode(self, mode):
        self.mode = mode
        self._modified = True

    def set_thickness(self, thickness):
        x1, y1 = self.p1
        x2, y2 = self.p2
        self.thickness = clamp(thickness, 0, min(x2 - x1, y2 - y1))
        self._modified = True

    def set_texture(
            self,
            texture: Texture,
            anchor_1: tuple[float, float] = (0, 0),
            anchor_2: tuple[float, float] = (1, 1),
    ):
        self._texture = texture

        self._screen_coords = [
            (self.p1.x, self.p1.y),
            (self.p2.x, self.p2.y),
        ]
        self._texels_coords = [
            anchor_1,
            anchor_2,
        ]

        self._texture_mapping = self._texture.get_texture_mapping(
            self._screen_coords,
            self._texels_coords,
        )

        self._modified = True

    def __copy__(self):
        new = Rectangle(
            *self.p1,
            *self.p2,
            mode = self.mode,
            color = self.color,
            thickness = self.thickness,
        )
        if hasattr(self, "_texture"):
            new.set_texture(self._texture, *self._texels_coords)
        return new
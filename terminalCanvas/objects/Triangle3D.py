from __future__ import annotations

from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Triangle3D(BaseObject):
    """
    A 3D triangle. Works with TCanvas and Camera, and can be displayed on TCanvasUI.

    You can specify the xyz coordinates of the 3 vertices of the triangle, as well as its
    color and backface culling mode. All parameters have a default value, so you don't have
    to specify everything.

    `Triangle3D` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, z1, x2, y2, z2, x3, y3, z3)` which sets all the xy values at once.

    You can also set a texture to your triangle with the `set_texture()` method. Keep in
    mind a few things:
    - First argument is always the texture, which is an instance of the `Texture` class.
      Create one first by using `texture = terminalCanvas.Texture("path/to/texture.png")`.
    - By default, the bottom-left triangle half of the texture will be mapped to your
      triangle. However, you can change the three anchor points of the texture.
        - For example, anchor_1 at (0.5, 0.5) will map (x1, y1) (first vertex of your
        triangle without the z value) to (0.5, 0.5) (center of your texture atlas).
    - Texture coordinate is always normalised, meaning its xy values always fall between
      0 and 1, where 0 is the minimum value and 1 being the maximum. Going outside this
      bound will result in an exception.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        canvas.depth_intensity = 0.05
        camera = tc.Camera(3, 3, 3, -0.65, 2.35, 0)

        color = (155, 200, 255)

        tri1 = tc.Triangle3D(
            1, 1, 1,
            1, 1, -1,
            0, -1, 0,
            color = color,
        )
        tri2 = tc.Triangle3D(
            1, 1, -1,
            -1, 1, -1,
            0, -1, 0,
            color = color,
        )
        tri3 = tc.Triangle3D(
            -1, 1, -1,
            -1, 1, 1,
            0, -1, 0,
            color = color,
        )
        tri4 = tc.Triangle3D(
            -1, 1, 1,
            1, 1, 1,
            0, -1, 0,
            color = color,
        )

        canvas.draw(tri1, camera)
        canvas.draw(tri2, camera)
        canvas.draw(tri3, camera)
        canvas.draw(tri4, camera)

        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `z1: int | float = 0`
    - `x2: int | float = 0`
    - `y2: int | float = 0`
    - `z2: int | float = 0`
    - `x3: int | float = 0`
    - `y3: int | float = 0`
    - `z3: int | float = 0`
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`
    - `backface_culling: bool = False`

    Public methods:
    - `set_points(x1, y1, z1, x2, y2, z2, x3, y3, z3)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_backface_culling(backface_culling: bool)`
    - `set_texture(
        texture: Texture,
        anchor_1: tuple[float, float] = (0, 0),
        anchor_2: tuple[float, float] = (0, 1),
        anchor_3: tuple[float, float] = (1, 1),
        )`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0, z1: float = 0, 
            x2: int | float = 0, y2: int | float = 0, z2: float = 0, 
            x3: int | float = 0, y3: int | float = 0, z3: float = 0, 
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
            backface_culling: bool = False,
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1, z1)
        self.p2 = Coord(x2, y2, z2)
        self.p3 = Coord(x3, y3, z3)
        self.color = color
        self.backface_culling = backface_culling
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1, z1 = round(self.p1)
        x2, y2, z2 = round(self.p2)
        x3, y3, z3 = round(self.p3)

        color = self.color
        texture = getattr(self, "_texture", None)

        if y2 < y1:
            x1, x2 = x2, x1
            y1, y2 = y2, y1
            z1, z2 = z2, z1
        if y3 < y1:
            x1, x3 = x3, x1
            y1, y3 = y3, y1
            z1, z3 = z3, z1
        if y3 < y2:
            x2, x3 = x3, x2
            y2, y3 = y3, y2
            z2, z3 = z3, z2

        x12 = interpolate(y1, x1, y2, x2)
        x23 = interpolate(y2, x2, y3, x3)
        x13 = interpolate(y1, x1, y3, x3)

        z12 = interpolate(y1, z1, y2, z2, round=False)
        z23 = interpolate(y2, z2, y3, z3, round=False)
        z13 = interpolate(y1, z1, y3, z3, round=False)

        x12.pop(-1)
        x123 = x12 + x23

        z12.pop(-1)
        z123 = z12 + z23

        m = len(x123) // 2
        if x13[m] < x123[m]:
            x_left, x_right = x13, x123
            z_left, z_right = z13, z123
        else:
            x_left, x_right = x123, x13
            z_left, z_right = z123, z13

        for y in range(y1, y3 + 1):
            i = y - y1
            left = x_left[i]
            right = x_right[i]
            z_segment = interpolate(left, z_left[i], right, z_right[i], round=False)
            for x in range(left, right + 1):
                z = z_segment[x-left]
                if texture is None:
                    self._add([x, y, color, z])
                else:
                    x_norm, y_norm = self._texture_mapping(x, y)
                    texture_color = texture.get_color_at(x_norm, y_norm)
                    self._add([x, y, texture_color, z])

    def set_points(self, x1, y1, z1, x2, y2, z2, x3, y3, z3):
        self.p1 = Coord(x1, y1, z1)
        self.p2 = Coord(x2, y2, z2)
        self.p3 = Coord(x3, y3, z3)
        self._modified = True

    def set_backface_culling(self, backface_culling):
        self.backface_culling = backface_culling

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
        new = Triangle3D(
            *self.p1,
            *self.p2,
            *self.p3,
            color = self.color,
            backface_culling = self.backface_culling,
        )
        if hasattr(self, "_texture"):
            new.set_texture(self._texture, *self._texels_coords)
        return new
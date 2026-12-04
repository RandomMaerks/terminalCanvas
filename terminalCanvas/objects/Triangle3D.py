from __future__ import annotations

from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Triangle3D(BaseObject):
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
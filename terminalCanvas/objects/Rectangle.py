from __future__ import annotations

from .BaseObject import BaseObject
from ..Coord import Coord
from ..helper import *

class Rectangle(BaseObject):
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
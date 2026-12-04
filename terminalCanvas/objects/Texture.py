from __future__ import annotations
from math import floor, ceil

from PIL import Image as PILImage
import numpy as np

from ..Coord import Coord
from ..helper import *

class Texture:
    def __init__(
            self,
            texture_dir: str,
            mode: str = "nearest_neighbor",
    ) -> None:
        self.set_texture(texture_dir)
        self.mode = mode

    def get_color_at(
            self,
            x: float, y: float,
    ) -> tuple[int, int, int, int]:
        """
        x, y in range 0 to 1.
        """

        texture_array = self.texture_array
        mode = self.mode

        width, height = self.width, self.height

        x = clamp(x, 0, 1)
        y = clamp(y, 0, 1)
        
        if mode == "nearest_neighbor":
            x = min(int(width * x), width - 1)
            y = min(int(height * y), height - 1)
            return texture_array[y, x]

        elif mode == "bilinear":
            lerp = self.interpolate_color

            x_pixel = (width - 1) * x
            x_floor, x_ceil = floor(x_pixel), ceil(x_pixel)

            y_pixel = (height - 1) * y
            y_floor, y_ceil = floor(y_pixel), ceil(y_pixel)
            
            color_y_floor = lerp(
                x_pixel,
                texture_array[y_floor, x_floor],
                texture_array[y_floor, x_ceil],
                x_floor, x_floor + 1,
            )
            color_y_ceil = lerp(
                x_pixel,
                texture_array[y_ceil, x_floor],
                texture_array[y_ceil, x_ceil],
                x_floor, x_floor + 1,
            )

            return lerp(y_pixel, color_y_floor, color_y_ceil, y_floor, y_floor + 1)

    def interpolate_color(
            self,
            value: float,
            color1: tuple[int, int, int, int],
            color2: tuple[int, int, int, int],
            value_min: float = 0,
            value_max: float = 1,
    ) -> tuple[int, int, int, int]:
        return tuple(
            (value_max - value) / (value_max - value_min) * c1 +
            (value - value_min) / (value_max - value_min) * c2
            for c1, c2 in zip(color1, color2)
        )

    def get_texture_mapping(
            self,
            screen_coords: list,
            texels_coords: list,
    ):
        if len(screen_coords) != len(texels_coords):
            raise ValueError(
                "Number of screen coordinates must be equal "
                "the number of texture coordinates / anchor "
                "points."
            )

        """
        Adopted from this answer on StackOverflow.
        I swear I've literally looked everywhere.
        I don't know how to do affine transformation.

        Great thanks to anonymous supposedly mathematician.
        https://stackoverflow.com/a/56259087
        """

        point_count = len(screen_coords)

        if point_count == 2:
            p1, p2 = screen_coords
            a1, a2 = texels_coords
            
            rw = abs(p2[0] - p1[0]) + 1
            rh = abs(p2[1] - p1[1]) + 1
            tw = abs(a2[0] - a1[0])
            th = abs(a2[1] - a1[1])

            A = np.array([
                [tw/rw, 0],
                [0, th/rh],
            ])
            t = np.array([
                min(p1[0], p2[0]), 
                min(p1[1], p2[1]),
            ])

            return lambda x, y: np.dot(A, (x, y) - t)

        elif point_count == 3:
            B = np.vstack([
                np.transpose(screen_coords),
                np.ones(point_count)
            ])

            D = 1.0 / np.linalg.det(B)
            
            entry = lambda r, d: \
                np.linalg.det(
                    np.delete(
                        np.vstack([r, B]),
                        (d + 1),
                        axis = 0
                    )
                )

            M = [
                [
                    (-1)**i * D * entry(R, i)
                    for i in range(point_count)
                ]
                for R in np.transpose(texels_coords)
            ]
            
            A, t = np.hsplit(np.array(M), [point_count - 1])
            t = np.transpose(t)[0]

            return lambda x, y: np.dot(A, (x, y)) + t

    def set_texture(self, texture_dir: str) -> None:
        img = PILImage.open(texture_dir).convert("RGBA")
        self.texture_array = np.array(img, dtype=np.uint8)

        self.width, self.height = img.size
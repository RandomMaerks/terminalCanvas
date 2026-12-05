import numpy as np

from .BaseCompoundObject import BaseCompoundObject
from .Triangle3D import Triangle3D
from .Line3D import Line3D
from ..Coord import Coord
from ..helper import *

class Cube(BaseCompoundObject):
    """
    A 3D cube. Works with TCanvas and Camera, and can be displayed on TCanvasUI.

    You can specify the 3D coordinate of the cube center with x1, y1, and z1, as well
    as the side length, mode (either "solid" for opaque faces, or "frame" for edges only),
    and color. All parameters have a default value, so you don't have to specify everything.

    `Cube` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, z1)` which sets all the xyz values at once.
    
    Since `Cube` is a 3D object, you can (and should) use it with a camera.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()
        camera = tc.Camera(3, 3, 3, -0.65, 2.35, 0)

        cube = tc.Cube(length=1)
        cube.set_color((100, 100, 100))

        canvas.draw(cube, camera)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `z1: int | float = 0`
    - `length: int | float = 1.0`
    - `mode: str = "solid"` (accepted values: "solid", "frame")
    - `color: tuple[int, int, int, int] = (0, 0, 0, 255)`

    Public methods:
    - `set_points(x1, y1, z1)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_length(length: int | float)`
    - `set_mode(mode: str)`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0, z1: float = 0,
            length: int | float = 1.0,
            mode: str = "solid",
            color: tuple[int, int, int, int] = (0, 0, 0, 255),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1, z1)
        self.length = length
        self.mode = mode
        self.color = color
        self._build()

    def _build(self):
        self._empty()

        p1 = self.p1
        length = self.length
        mode = self.mode
        color = self.color

        faces = [
            ((0, 1, 2, 3), (1, 2, 0), (3, 0, 2)),
            ((5, 4, 7, 6), (5, 4, 6), (7, 6, 4)),
            ((1, 5, 6, 2), (2, 1, 5), (6, 2, 5)),
            ((0, 3, 7, 4), (0, 3, 4), (7, 4, 3)),
            ((2, 6, 7, 3), (2, 6, 3), (7, 3, 6)),
            ((0, 4, 5, 1), (1, 0, 5), (4, 5, 0)),
        ]

        halflen = length / 2
        vertices = np.array([
            [-halflen, -halflen, -halflen],
            [ halflen, -halflen, -halflen],
            [ halflen,  halflen, -halflen],
            [-halflen,  halflen, -halflen],
            [-halflen, -halflen,  halflen],
            [ halflen, -halflen,  halflen],
            [ halflen,  halflen,  halflen],
            [-halflen,  halflen,  halflen],
        ])

        for face, tri1, tri2 in faces:
            if mode == "solid":
                self._add(Triangle3D(
                    *(p1 + vertices[tri1[0]]),
                    *(p1 + vertices[tri1[1]]),
                    *(p1 + vertices[tri1[2]]),
                    color = color,
                    backface_culling = True,
                ))

                self._add(Triangle3D(
                    *(p1 + vertices[tri2[0]]),
                    *(p1 + vertices[tri2[1]]),
                    *(p1 + vertices[tri2[2]]),
                    color = color,
                    backface_culling = True,
                ))
            
            elif mode == "frame":
                for i in range(4):
                    self._add(Line3D(
                        *(p1 + vertices[face[i]]),
                        *(p1 + vertices[face[i+1 if i+1 < 4 else 0]]),
                        color = color,
                    ))

    def set_point(self, x1: int | float, y1: int | float, z1: float):
        self.p1 = Coord(x1, y1, z1)
        self._modified = True

    def set_length(self, length: int | float):
        self.length = length
        self._modified = True

    def set_mode(self, mode: str):
        self.mode = mode
        self._modified = True

    def __copy__(self):
        return Cube(
            *self.p1,
            length = self.length,
            mode = self.mode,
            color = self.color
        )
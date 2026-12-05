from PIL import Image as PILImage
import numpy as np

from .BaseObject import BaseObject
from ..Coord import Coord

class Image(BaseObject):
    """
    A 2D image. Works with TCanvas and TCanvasUI. Does not work with Camera.

    You can specify the top-left (x1, y1) coordinate of the image, as well as the image
    source file (absolute or relative), and the size (width and height). All parameters
    have a default value, so you don't have to specify everything.

    By default, `size` will be `None`, which means the original dimension of the image
    is preserved. You can resize it to a specific dimension by passing a tuple with values
    (width, height) to the `size` argument.

    `Image` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvas()

        # The referenced "./hello.png" is not a real image file.
        image = tc.Image(image_dir="./hello.png")
        image.set_points(3, 4)

        canvas.draw(image)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `image_dir: str = None`
    - `size: tuple[int, int] | None = None`

    Public methods:
    - `set_points(x1, y1)`
    - `set_image_dir(image_dir: str)`
    - `set_size(size: tuple[int, int])`
    """

    def __init__(
            self,
            x1: int | float = 0, y1: int | float = 0,
            image_dir: str = None,
            size: tuple[int, int] | None = None
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.image_dir = image_dir
        self.size = size
        self._build()

    def _build(self):      
        self._empty()
          
        x1, y1 = round(self.p1)

        image_dir = self.image_dir
        size = self.size

        if image_dir is None:
            return 
        
        img = PILImage.open(image_dir).convert("RGBA")
        if size is not None:
            img = img.resize(size)
        res = np.array(img, dtype=np.uint8)

        for y in range(len(res)):
            for x, color in enumerate(res[y]):
                self._add([x + x1, y + y1, tuple(color)])

    def set_points(self, x1, y1):
        self.p1 = Coord(x1, y1)
        self._modified = True

    def set_image_dir(self, image_dir):
        self.image_dir = image_dir
        self._modified = True

    def set_size(self, size):
        self.size = size
        self._modified = True

    def __copy__(self):
        return Image(
            *self.p1,
            image_dir = self.image_dir,
            size = self.size
        )
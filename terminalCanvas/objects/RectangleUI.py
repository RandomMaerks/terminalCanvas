from .BaseObject import BaseObject
from ..Coord import Coord

class RectangleUI(BaseObject):
    """
    A UI / text-based rectangle. Works with and TCanvasUI. Does not work with TCanvas.

    You can specify the top-left (x1, y1) and bottom-right coordinates (x2, y2) of the
    bounding box of the rectangle, as well as the drawing mode, printed character ("solid"
    mode only), color, and background color. All parameters have a default value, so you
    don't have to specify everything.

    `RectangleUI` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1, x2, y2)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvasUI()

        rect = tc.RectangleUI(1, 1, canvas.width-2, canvas.height-2)
        rect.set_mode("frame_double")

        canvas.draw(rect)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `x2: int | float = 0`
    - `y2: int | float = 0`
    - `mode: str = "solid"` (accepted values: "solid", "frame", "frame_bold", 
                                                "frame_round", "frame_double",
                                                "block_out", "block_in",
                                                "block_thick", "block_even",)
    - `char: str = "█"`
    - `color: tuple[int, int, int, int] = (255, 255, 255, 255)`
    - `background_color: tuple[int, int, int, int] = (0, 0, 0, 0)`

    Public methods:
    - `set_points(x1, y1, x2, y2)`
    - `set_char(char: str)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_mode(mode: str)`
    - `set_background_color(color: tuple[int, int, int, int])`
    """

    def __init__(
            self, 
            x1: int | float = 0, y1: int | float = 0, 
            x2: int | float = 0, y2: int | float = 0, 
            mode: str = "frame",
            char: str = "█",
            color: tuple[int, int, int, int] = (255, 255, 255, 255),
            background_color: tuple[int, int, int, int] = (0, 0, 0, 0),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self.color = color
        self.background_color = background_color
        self.mode = mode
        self.char = char
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1 = round(self.p1)
        x2, y2 = round(self.p2)

        color = self.color
        mode = self.mode
        char = self.char
        background_color = self.background_color

        if x1 > x2: x1, x2 = x2, x1
        if y1 > y2: y1, y2 = y2, y1
        
        if mode == "solid":
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    self._add([x, y, color, char])

        elif mode in (
            "frame", "frame_bold", "frame_round", "frame_double",
            "block_out", "block_in", "block_thick", "block_even",
        ):
            if mode == "frame":
                top    = ["┌", "─"]
                right  = ["┐", "│"]
                bottom = ["┘", "─"]
                left   = ["└", "│"]
            if mode == "frame_bold":
                top    = ["┏", "━"]
                right  = ["┓", "┃"]
                bottom = ["┛", "━"]
                left   = ["┗", "┃"]
            if mode == "frame_double":
                top    = ["╔", "═"]
                right  = ["╗", "║"]
                bottom = ["╝", "═"]
                left   = ["╚", "║"]
            elif mode == "frame_round":
                top    = ["╭", "─"]
                right  = ["╮", "│"]
                bottom = ["╯", "─"]
                left   = ["╰", "│"]

            elif mode == "block_out":
                top    = ["▛", "▀"]
                right  = ["▜", "▐"]
                bottom = ["▟", "▄"]
                left   = ["▙", "▌"]
            elif mode == "block_in":
                top    = ["▗", "▄"]
                right  = ["▖", "▌"]
                bottom = ["▘", "▀"]
                left   = ["▝", "▐"]
            elif mode == "block_thick":
                top    = ["█", "█"]
                right  = ["█", "█"]
                bottom = ["█", "█"]
                left   = ["█", "█"]
            elif mode == "block_even":
                top    = ["█", "▀"]
                right  = ["█", "█"]
                bottom = ["█", "▄"]
                left   = ["█", "█"]

            for x in range(x1, x2):
                self._add([x, y1, color, top[0] if x==x1 else top[1], background_color])
                self._add([x+1, y2, color, bottom[0] if x+1==x2 else bottom[1], background_color])
            
            for y in range(y1, y2):
                self._add([x1, y+1, color, left[0] if y+1==y2 else left[1], background_color])
                self._add([x2, y, color, right[0] if y==y1 else right[1], background_color])

    def set_points(self, x1, y1, x2, y2):
        self.p1 = Coord(x1, y1)
        self.p2 = Coord(x2, y2)
        self._modified = True

    def set_background_color(self, background_color: tuple[int, int, int, int]):
        self.background_color = background_color
        self._modified = True

    def set_mode(self, mode):
        self.mode = mode
        self._modified = True

    def set_char(self, char):
        self.char = char
        self._modified = True

    def __copy__(self):
        return RectangleUI(
            *self.p1,
            *self.p2,
            mode = self.mode,
            char = self.char,
            color = self.color,
            background_color = self.background_color
        )
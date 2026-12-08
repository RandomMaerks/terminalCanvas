import textwrap

from .BaseObject import BaseObject
from ..Coord import Coord

class TextUI(BaseObject):
    """
    A UI textbox. Works with and TCanvasUI. Does not work with TCanvas.

    You can specify the 2D coordinate (x1, y1) of the textbox anchor point, as well as
    the message / text content, x anchor, maximum width and height, long text cutoff mode,
    and color. All parameters have a default value, so you don't have to specify everything.

    `TextUI` has a few setter methods, usually named `set_<attribute_name>()` where the
    attribute names are the same as the parameter names seen below, with the exception
    of `set_points(x1, y1)` which sets all the xy values at once.
    
    Example:

    .. code-block:: python

        import terminalCanvas as tc

        canvas = tc.TCanvasUI()

        text = tc.TextUI(
            1, 1,
            max_width = 20,
            color = (255, 255, 0)
        )
        text.set_message("The quick brown fox jumps over the lazy dog.")

        canvas.draw(text)
        canvas.show()
        canvas.end()

    Parameters:
    - `x1: int | float = 0`
    - `y1: int | float = 0`
    - `message: str = ""`
    - `anchor_x: str = "left"` (accepted values: "left", "center", "right")
    - `max_width: int = None`
    - `max_height: int = None`
    - `cutoff: str = "whole"` (accepted values: "naive", "whole")
    - `color: tuple[int, int, int, int] = (255, 255, 255, 255)`
    - `background_color: tuple[int, int, int, int] = (0, 0, 0, 0)`

    Public methods:
    - `set_points(x1, y1)`
    - `set_color(color: tuple[int, int, int, int])`
    - `set_message(message: str)`
    - `set_anchor_x(anchor_x: str)`
    - `set_max_width(max_width: int)`
    - `set_max_height(max_height: int)`
    - `set_cutoff(cutoff: str)`
    - `set_background_color(background_color: tuple[int, int, int, int])`
    """

    def __init__(
            self, 
            x1: int | float = 0, y1: int | float = 0, 
            message: str = "",
            anchor_x: str = "left",
            max_width: int = None,
            max_height: int = None,
            cutoff: str = "whole",
            color: tuple[int, int, int, int] = (255, 255, 255, 255),
            background_color: tuple[int, int, int, int] = (0, 0, 0, 0),
    ) -> None:

        super().__init__()

        self.p1 = Coord(x1, y1)
        self.message = message
        self.anchor_x = anchor_x
        self.color = color
        self.background_color = background_color
        self.max_width = max_width
        self.max_height = max_height
        self.cutoff = cutoff
        self._build()

    def _build(self):
        self._empty()
        
        x1, y1 = round(self.p1)

        messages = self.message.split("\n")
        anchor_x = self.anchor_x
        color = self.color
        background_color = self.background_color
        max_width = self.max_width
        max_height = self.max_height
        cutoff = self.cutoff

        if max_width is not None:
            if max_width <= 0:
                raise ValueError("max_width must be a positive integer.")

            sepmessages = []

            for message in messages:
                message_length = len(message)

                if message_length < max_width:
                    sepmessages.append(message)
                    continue

                if cutoff == "naive":
                    separated = [message[x:x+max_width] for x in range(0, len(message), max_width)]

                    for x in separated:
                        sepmessages.append(x)

                elif cutoff == "whole":
                    newtext = textwrap.wrap(
                        message,
                        width = max(1, max_width)
                    )
                    for text in newtext:
                        sepmessages.append(text)
                            
            if max_height is not None and len(sepmessages) > max_height:
                messages = sepmessages[:max_height+1]
            else:
                messages = sepmessages
        
        y = 0
        for message in messages:
            totalWidth = len(message)

            if anchor_x == "left": xOff = 0
            elif anchor_x == "center": xOff = -(totalWidth)//2
            elif anchor_x == "right": xOff = -(totalWidth)

            for x, char in enumerate(message):
                self._add([x1 + x + xOff, y1 + y, color, char, background_color])

            y += 1

    def set_points(self, x1, y1):
        self.p1 = Coord(x1, y1)
        self._modified = True

    def set_background_color(self, background_color: tuple[int, int, int, int]):
        self.background_color = background_color
        self._modified = True

    def set_message(self, message):
        self.message = message
        self._modified = True

    def set_anchor_x(self, anchor_x):
        self.anchor_x = anchor_x
        self._modified = True

    def set_max_width(self, max_width):
        self.max_width = max_width
        self._modified = True

    def set_max_height(self, max_height):
        self.max_height = max_height
        self._modified = True

    def set_cutoff(self, cutoff):
        self.cutoff = cutoff
        self._modified = True

    def __copy__(self):
        return TextUI(
            *self.p1,
            message = self.message,
            anchor_x = self.anchor_x, anchor_y = self.anchor_y,
            max_width = self.max_width, max_height = self.max_height,
            cutoff = self.cutoff,
            color = self.color,
            background_color = self.background_color
        )
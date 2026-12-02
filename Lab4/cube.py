from shape import Shape
from line import Line
from rectangle import Rectangle


class Cube(Line, Rectangle):
    def __init__(self, x1, y1, x2, y2):
        Shape.__init__(self, x1, y1, x2, y2)

        width = abs(x2 - x1)
        height = abs(y2 - y1)

        offset_x = width * 0.4
        offset_y = height * 0.4

        self.front = Rectangle(
            x1, y1,
            x1 + width, y1 + height
        )

        self.back = Rectangle(
            x1 + offset_x,
            y1 - offset_y,
            x1 + offset_x + width,
            y1 - offset_y + height
        )

        self.edges = [
            Line(
                x1 - width,
                y1 - height,
                x1 - width + offset_x,
                y1 - height - offset_y
            ),
            Line(
                x1 + width,
                y1 - height,
                x1 + width + offset_x,
                y1 - height - offset_y
            ),
            Line(
                x1 - width,
                y1 + height,
                x1 - width + offset_x,
                y1 + height - offset_y
            ),
            Line(
                x1 + width,
                y1 + height,
                x1 + width + offset_x,
                y1 + height - offset_y
            )
        ]

    def show(self, canvas):
        Rectangle.show(self.front, canvas)
        Rectangle.show(self.back, canvas)

        for edge in self.edges:
            Line.show(edge, canvas)
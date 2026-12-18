from shape import Shape
from line import Line
from ellipse import Ellipse


class LineWithCircles(Line, Ellipse):
    def __init__(self, x1, y1, x2, y2):
        Shape.__init__(self, x1, y1, x2, y2)

        radius = 5

        self.circles = [
            Ellipse(
                x1 - radius, y1 - radius,
                x1 + radius, y1 + radius,
                fill_color="black"
            ),
            Ellipse(
                x2 - radius, y2 - radius,
                x2 + radius, y2 + radius,
                fill_color="black"
            )
        ]

    def show(self, canvas):
        Line.show(self, canvas)

        for circle in self.circles:
            Ellipse.show(circle, canvas)
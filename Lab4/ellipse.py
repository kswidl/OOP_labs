from shape import Shape


class Ellipse(Shape):
    def __init__(self, x1, y1, x2, y2, fill_color="yellow"):
        super().__init__(
            min(x1, x2),
            min(y1, y2),
            max(x1, x2),
            max(y1, y2)
        )

        self.fill_color = fill_color

    def show(self, canvas):
        x1, y1, x2, y2 = self.get_coords()

        canvas.create_oval(
            x1, y1, x2, y2,
            outline="black",
            fill=self.fill_color,
            width=2
        )
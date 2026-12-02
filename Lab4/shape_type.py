from enum import Enum


class ShapeType(Enum):
    POINT = "Крапка"
    LINE = "Лінія"
    RECTANGLE = "Прямокутник"
    ELLIPSE = "Еліпс"
    LINE_WITH_CIRCLES = "Лінія з кружками"
    CUBE = "Каркасний куб"
import math
import random
from enum import Enum

shapes = {
    "I": [
        [
            [6, 6, 6, 6],
        ],
        [
            [6],
            [6],
            [6],
            [6],
        ],
    ],
    "J": [
        [
            [4, 0, 0],
            [4, 4, 4],
        ],
        [
            [4, 4],
            [4, 0],
            [4, 0],
        ],
        [
            [4, 4, 4],
            [0, 0, 4],
        ],
        [
            [0, 4],
            [0, 4],
            [4, 4],
        ],
    ],
    "L": [
        [
            [0, 0, 11],
            [11, 11, 11],
        ],
        [
            [11, 0],
            [11, 0],
            [11, 11],
        ],
        [
            [11, 11, 11],
            [11, 0, 0],
        ],
        [
            [11, 11],
            [0, 11],
            [0, 11],
        ],
    ],
    "O": [
        [
            [3, 3],
            [3, 3],
        ]
    ],
    "S": [
        [
            [0, 2, 2],
            [2, 2, 0],
        ],
        [
            [2, 0],
            [2, 2],
            [0, 2],
        ],
    ],
    "Z": [
        [
            [1, 1, 0],
            [0, 1, 1],
        ],
        [
            [0, 1],
            [1, 1],
            [1, 0],
        ],
    ],
    "T": [
        [
            [0, 5, 0],
            [5, 5, 5],
        ],
        [
            [5, 0],
            [5, 5],
            [5, 0],
        ],
        [
            [5, 5, 5],
            [0, 5, 0],
        ],
        [
            [0, 5],
            [5, 5],
            [0, 5],
        ],
    ],
}


class Direction(Enum):
    CW = 1
    CCW = -1


class Position:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y


class Piece:
    def __init__(self) -> None:
        self._next = None
        self.position = Position(0, 0)
        self.update()

    def _get_shape(self) -> str:
        return random.choice(list(shapes.keys()))

    def update(self) -> None:
        if self._next is None:
            self._next = self._get_shape()

        self._shape = self._next
        self._rotation = 0
        self.current = shapes[self._shape][self._rotation]
        self.position.x = 5 - math.ceil(len(self.current[0]) / 2)
        self.position.y = 0
        self._next = self._get_shape()
        self.next_output = shapes[self._next][0]

    def rotate(self, direction: Direction) -> None:
        self._rotation += direction.value
        max_rotation = len(shapes[self._shape]) - 1

        if self._rotation < 0:
            self._rotation = max_rotation
        if self._rotation > max_rotation:
            self._rotation = 0

        self.current = shapes[self._shape][self._rotation]

    def move(self, dx: int, dy: int) -> None:
        assert dy >= 0, "a piece can not move up"
        self.position.x += dx
        self.position.y += dy


def main() -> None:
    piece = Piece()
    for _ in range(4):
        piece.update()
        display(piece)


def display(piece) -> None:
    assert piece.current
    for line in piece.current:
        print(line)
    print(piece.position)
    print()
    assert piece.next
    for line in piece.next:
        print(line)
    print()
    print("---------")
    print()


if __name__ == "__main__":
    main()

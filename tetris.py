import os
import select
import shutil
import sys
import termios
import time
import tty
from copy import copy

from piece import Direction, Piece
from rich.align import Align
from rich.live import Live
from rich.panel import Panel


class LiveTetris:
    _field = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
    _GAMEOVER = [[f" {ch}" for ch in word] for word in ["GAME", "OVER"]]

    def __init__(self, level: int = 1) -> None:
        self._piece = Piece()
        self._check_term_size()
        self._fd = sys.stdin.fileno()
        self._cell = "[]"
        self._empty_cell = " " * len(self._cell)
        self._timer = 0.0
        self._level = level
        self._game_over = False
        self._live = None

    def __enter__(self):
        self._old = termios.tcgetattr(self._fd)
        tty.setcbreak(self._fd)
        return self

    def __exit__(self, *args):
        termios.tcsetattr(self._fd, termios.TCSADRAIN, self._old)
        return False

    def _check_term_size(self) -> None:
        columns, lines = shutil.get_terminal_size()
        if columns < 47 or lines < 24:
            sys.exit("Terminal is too small.")

    def _get_key(self) -> str | None:
        termios.tcflush(self._fd, termios.TCIFLUSH)
        rlist = select.select([self._fd], [], [], 0.5 / self._level)[0]
        if rlist:
            return os.read(self._fd, 6).decode()

        return None

    def _prepare_output(self) -> Panel:
        output = []
        line_start = " " * 10
        left_border = "▐"  # "┃"
        right_border = "▌"  # "┃"
        lower_border = "▀" * len(self._cell)  # "━━"
        lower_left_corner = "▝"  # "┗"
        lower_right_corner = "▘"  # "┛"
        field_width = len(self._field[0])
        output.append(line_start + " " + self._empty_cell * field_width + " ")

        for i, row in enumerate(self._field):
            line = []
            line.append(line_start)
            line.append(left_border)
            y = i - self._piece.position.y

            for j, cell in enumerate(row):
                x = j - self._piece.position.x

                idy = 7
                jdx = 3
                if (
                    self._game_over
                    and idy <= i < idy + len(self._GAMEOVER)
                    and jdx <= j < jdx + len(self._GAMEOVER[i - idy])
                ):
                    line.append(
                        f"[bold red]{self._GAMEOVER[i - idy][j - jdx]}[/]"
                    )
                elif (
                    0 <= y < len(self._piece.current)
                    and 0 <= x < len(self._piece.current[0])
                    and self._piece.current[y][x]
                ):
                    if cell and not self._get_key:
                        raise ValueError(f"Cell ({i},{j}) already taken")
                    line.append(
                        f"[bold color({self._piece.current[y][x]})]"
                        f"{self._cell}[/]"
                    )
                else:
                    line.append(
                        f"[bold color({cell})]{self._cell}[/]"
                        if cell
                        else self._empty_cell
                    )

            line.append(right_border)
            if i == 5:
                line.append(" [white]Next:[/]    ")
            elif i > 5 and i - 6 < len(self._piece.next_output):
                line.append(" ")
                for cell in self._piece.next_output[i - 6]:
                    if cell:
                        line.append(f"[bold color({cell})]{self._cell}[/]")
                    else:
                        line.append(self._empty_cell)
            else:
                line.append(" " * 10)
            output.append("".join(line))

        output.append(
            line_start
            + lower_left_corner
            + lower_border * field_width
            + lower_right_corner
        )

        return Panel(
            "\n".join(output),
            expand=False,
            border_style="black",
            title="[white]Live Tetris[/]",
            style="black",
        )

    def _handle_input(self) -> None:
        key = self._get_key()

        match key:
            case "l" | "\x1b[C":  # right arrow
                self._move(1, 0)
            case "h" | "\x1b[D":  # left arrow
                self._move(-1, 0)
            case "k" | "\x1b[A":  # up arrow
                self._rotate(Direction.CW)
            case "j" | "\x1b[B":  # down arrow
                self._soft_drop()
            case " ":
                self._hard_drop()
            case "z":
                self._rotate(Direction.CCW)
            case "q":
                self._game_over = True

    def _move_allowed(self, dx: int, dy: int, piece=None) -> bool:
        test_piece = self._piece if piece is None else piece

        for i, row in enumerate(test_piece.current):
            y = i + test_piece.position.y + dy

            if y < 0 or y > len(self._field) - 1:
                return False

            for j, cell in enumerate(row):
                x = j + test_piece.position.x + dx
                if (
                    x < 0
                    or x > len(self._field[y]) - 1
                    or cell
                    and self._field[y][x]
                ):
                    return False

        return True

    def _remove_row(self, row) -> None:
        for i in range(row, 0, -1):
            self._field[i] = self._field[i - 1]
        self._field[0] = [0 for i in self._field[0]]

    def _update_field(self) -> None:
        for i, row in enumerate(self._piece.current):
            y = i + self._piece.position.y
            if y < 0 or y > len(self._field) - 1:
                raise IndexError("The piece doesn't fit in the field")

            for j, cell in enumerate(row):
                x = j + self._piece.position.x
                if (
                    x < 0
                    or x > len(self._field[y]) - 1
                    or cell
                    and self._field[y][x]
                ):
                    raise IndexError(
                        "The piece doesn't fit in the field or cell is taken"
                    )
                elif cell:
                    self._field[y][x] = cell

            if all(self._field[y]):
                self._remove_row(y)

        self._piece.update()
        if not self._move_allowed(0, 0):
            self._game_over = True

    def _advance(self, step: float | None = None) -> bool:
        if step is None:
            step = 1 / self._level
        timer = time.time()
        if timer - self._timer > step:
            self._timer = timer
            if self._move_allowed(0, 1):
                self._piece.move(0, 1)
            else:
                self._update_field()
                return False

        return True

    def _move(self, dx, dy) -> None:
        if self._move_allowed(dx, dy):
            self._piece.move(dx, dy)

    def _rotate(self, direction: Direction) -> None:
        tmp_piece = copy(self._piece)
        tmp_piece.rotate(direction)

        dx = len(self._piece.current[0]) - len(tmp_piece.current[0])
        dy = int((len(self._piece.current) - len(tmp_piece.current)) / 2)
        step = 1 if dx > 0 else -1
        for idx in range(int(dx / 2), dx + step, step):
            if self._move_allowed(idx, dy, tmp_piece):
                self._piece.rotate(direction)
                self._piece.move(idx, dy)
                return

    def _hard_drop(self) -> None:
        while self._advance(0.1 / self._level):
            self._live_update()

    def _soft_drop(self) -> None:
        self._advance(0)

    def _live_update(self) -> None:
        if self._live is None:
            raise ValueError("live is not assigned")
        self._live.update(
            Align(self._prepare_output(), align="center"),
            refresh=True,
        )

    def live_display(self) -> None:
        with Live(
            self._prepare_output(), transient=False, auto_refresh=False
        ) as live:
            self._live = live
            while True:
                self._handle_input()
                self._advance()
                self._live_update()
                if self._game_over:
                    self._live = None
                    return


def main() -> None:
    with LiveTetris(level=1) as tetris:
        tetris.live_display()


if __name__ == "__main__":
    main()

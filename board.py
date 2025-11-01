# board.py

import pygame as pg

from settings import (
    BOARD_LEFT,
    BOARD_TOP,
    CELL_WIDTH,
    CELL_HEIGHT,
    LIGHT_SQUARE,
    DARK_SQUARE,
    CORNER_SQUARE,
    CENTER_SQUARE,
    ACCENT_COLOR,
    ACCENT_DARK,
    TEXT_SECONDARY,
)
from game_state import (
    All_pieces,
    Attacker_pieces,
    Defender_pieces,
    king_loc,
)
from pieces import Piece


class ChessBoard:
    def __init__(self, screen, size=9):
        self.screen = screen
        self.rows = size
        self.columns = size

    def draw_empty(self, highlight_from=None, highlight_to=None):
        for r in range(self.rows):
            for c in range(self.columns):
                x = BOARD_LEFT + c * CELL_WIDTH
                y = BOARD_TOP + r * CELL_HEIGHT

                if (r == 0 and c == 0) or (r == 0 and c == self.columns - 1) or \
                   (r == self.rows - 1 and c == 0) or (r == self.rows - 1 and c == self.columns - 1):
                    color = CORNER_SQUARE
                elif r == self.rows // 2 and c == self.columns // 2:
                    color = CENTER_SQUARE
                else:
                    color = LIGHT_SQUARE if (r + c) % 2 == 0 else DARK_SQUARE

                pg.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))

                # coordinates
                if c == 0:
                    f = pg.font.SysFont("Arial", 12)
                    self.screen.blit(f.render(str(r + 1), True, TEXT_SECONDARY), (x + 2, y + 2))
                if r == self.rows - 1:
                    f = pg.font.SysFont("Arial", 12)
                    self.screen.blit(f.render(chr(65 + c), True, TEXT_SECONDARY),
                                     (x + CELL_WIDTH - 12, y + CELL_HEIGHT - 15))

        # highlights
        if highlight_from:
            self._draw_highlight(highlight_from, (255, 255, 0, 100))
        if highlight_to:
            self._draw_highlight(highlight_to, (0, 255, 0, 100))

        # border
        board_rect = pg.Rect(
            BOARD_LEFT - 5,
            BOARD_TOP - 5,
            self.columns * CELL_WIDTH + 10,
            self.rows * CELL_HEIGHT + 10,
        )
        pg.draw.rect(self.screen, ACCENT_DARK, board_rect, 8, border_radius=3)
        pg.draw.rect(self.screen, ACCENT_COLOR, board_rect, 4, border_radius=3)

    def _draw_highlight(self, pos, color):
        r, c = pos
        x = BOARD_LEFT + c * CELL_WIDTH
        y = BOARD_TOP + r * CELL_HEIGHT
        surf = pg.Surface((CELL_WIDTH, CELL_HEIGHT), pg.SRCALPHA)
        surf.fill(color)
        self.screen.blit(surf, (x, y))

    def init_pieces(self):
        """
        Same layout as your original code: king + 8 defenders around, 12 attackers.
        """
        All_pieces.clear()
        Attacker_pieces.clear()
        Defender_pieces.clear()
        king_loc.clear()

        mid = self.rows // 2

        # attackers (12)
        attacker_positions = [
            (0, 3), (0, 4), (0, 5),
            (3, 0), (4, 0), (5, 0),
            (self.rows - 1, 3), (self.rows - 1, 4), (self.rows - 1, 5),
            (3, self.columns - 1), (4, self.columns - 1), (5, self.columns - 1)
        ]

        for r, c in attacker_positions:
            p = Piece(self.screen, "a", r, c)
            All_pieces.append(p)
            Attacker_pieces.append(p)

        # defenders around king
        defender_positions = [
            (mid - 1, mid), (mid, mid - 1), (mid, mid + 1), (mid + 1, mid),
            (mid - 2, mid), (mid, mid - 2), (mid, mid + 2), (mid + 2, mid)
        ]
        for r, c in defender_positions:
            p = Piece(self.screen, "d", r, c)
            All_pieces.append(p)
            Defender_pieces.append(p)

        # king
        king = Piece(self.screen, "k", mid, mid)
        All_pieces.append(king)
        Defender_pieces.append(king)
        king_loc.extend([mid, mid])

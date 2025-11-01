# pieces.py

import pygame as pg

from settings import (
    BOARD_LEFT,
    BOARD_TOP,
    CELL_WIDTH,
    CELL_HEIGHT,
    PIECE_RADIUS,
    ATTACKER_PIECE_COLOR,
    DEFENDER_PIECE_COLOR,
    KING_PIECE_COLOR,
    ACCENT_COLOR,
    ANIMATION_SPEED,
)
from utils import PIECE_IMAGES


class Piece:
    def __init__(self, screen, piece_type, row, col):
        self.screen = screen
        self.piece_type = piece_type  # 'a', 'd', 'k'
        self.row = row
        self.col = col

        # animation
        self.animating = False
        self.anim_start_pos = None
        self.anim_end_pos = None
        self.anim_progress = 0.0

    def start_animation(self, from_row, from_col, to_row, to_col):
        self.animating = True
        self.anim_start_pos = (from_row, from_col)
        self.anim_end_pos = (to_row, to_col)
        self.anim_progress = 0.0

    def update_animation(self, dt):
        if not self.animating:
            return
        self.anim_progress += dt / ANIMATION_SPEED
        if self.anim_progress >= 1.0:
            self.anim_progress = 1.0
            self.animating = False

    def get_draw_pos(self):
        if self.animating and self.anim_start_pos and self.anim_end_pos:
            sr, sc = self.anim_start_pos
            er, ec = self.anim_end_pos
            t = self.anim_progress
            # smoothstep
            t = t * t * (3 - 2 * t)
            cr = sr + (er - sr) * t
            cc = sc + (ec - sc) * t
            return cr, cc
        return self.row, self.col

    def draw(self):
        draw_row, draw_col = self.get_draw_pos()
        cx = BOARD_LEFT + draw_col * CELL_WIDTH + CELL_WIDTH // 2
        cy = BOARD_TOP + draw_row * CELL_HEIGHT + CELL_HEIGHT // 2

        if self.piece_type == "a":
            key = "attacker"
            color = ATTACKER_PIECE_COLOR
        elif self.piece_type == "d":
            key = "defender"
            color = DEFENDER_PIECE_COLOR
        else:
            key = "king"
            color = KING_PIECE_COLOR

        if key in PIECE_IMAGES:
            img = PIECE_IMAGES[key]
            rect = img.get_rect(center=(cx, cy))
            self.screen.blit(img, rect)
        else:
            pg.draw.circle(self.screen, (0, 0, 0), (cx + 3, cy + 3), PIECE_RADIUS)
            pg.draw.circle(self.screen, color, (cx, cy), PIECE_RADIUS)
            pg.draw.circle(self.screen, (0, 0, 0), (cx, cy), PIECE_RADIUS, 2)

        # selection ring is drawn in game.py, not here

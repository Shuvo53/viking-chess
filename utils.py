# utils.py

import os
import pygame as pg

from settings import (
    CELL_WIDTH,
    CELL_HEIGHT,
    ACCENT_COLOR,
    TEXT_COLOR,
)

# this dict will be filled once in main.py
PIECE_IMAGES = {}  # {'attacker': Surface, 'defender': Surface, 'king': Surface}


def load_piece_images():
    """
    Try to load piece images from images/ directory.
    If any is missing, we will fall back to colored circles.
    """
    global PIECE_IMAGES

    piece_files = {
        "attacker": "b_pawn.png",
        "defender": "w_pawn.png",
        "king": "king.png",
    }

    if not os.path.exists("images"):
        print("images/ directory not found. Game will draw circles instead.")
        return

    for key, filename in piece_files.items():
        path = os.path.join("images", filename)
        if not os.path.exists(path):
            print(f"Image not found: {path} (using circle for {key})")
            continue
        try:
            img = pg.image.load(path)
            img = pg.transform.scale(img, (int(CELL_WIDTH * 0.75), int(CELL_HEIGHT * 0.75)))
            PIECE_IMAGES[key] = img
        except Exception as e:
            print(f"Error loading {path}: {e}")


def play_sound(path):
    try:
        snd = pg.mixer.Sound(path)
        snd.play()
    except Exception:
        # ignore errors if sound missing or mixer not init
        pass


def draw_gradient_rect(screen, rect, color1, color2):
    """Vertical gradient for buttons."""
    import pygame as pg

    for i in range(rect.height):
        ratio = i / rect.height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pg.draw.line(screen, (r, g, b), (rect.x, rect.y + i), (rect.x + rect.width, rect.y + i))


def draw_text_with_shadow(screen, text, font, pos, color=TEXT_COLOR, shadow_offset=2):
    shadow = font.render(text, True, (0, 0, 0))
    txt = font.render(text, True, color)
    screen.blit(shadow, (pos[0] + shadow_offset, pos[1] + shadow_offset))
    screen.blit(txt, pos)

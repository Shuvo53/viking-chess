# ui.py

import pygame as pg

from settings import (
    ACCENT_COLOR,
    BUTTON_NORMAL,
    BUTTON_HOVER,
    BUTTON_CLICK,
    TEXT_COLOR,
)
from utils import draw_gradient_rect


class EnhancedButton:
    def __init__(self, x, y, text, screen, font, width=250, height=65):
        self.x = x
        self.y = y
        self.text = text
        self.screen = screen
        self.font = font
        self.width = width
        self.height = height

    def draw(self, mouse_clicked):
        pos = pg.mouse.get_pos()
        button_rect = pg.Rect(self.x, self.y, self.width, self.height)

        is_hover = button_rect.collidepoint(pos)

        if is_hover and mouse_clicked:
            color_top = BUTTON_CLICK
            color_bottom = BUTTON_NORMAL
            scale = 0.98
            action = True
        elif is_hover:
            color_top = BUTTON_HOVER
            color_bottom = (50, 100, 150)
            scale = 1.02
            action = False
        else:
            color_top = BUTTON_NORMAL
            color_bottom = (50, 100, 150)
            scale = 1.0
            action = False

        scaled_rect = pg.Rect(
            self.x + (self.width * (1 - scale)) / 2,
            self.y + (self.height * (1 - scale)) / 2,
            self.width * scale,
            self.height * scale,
        )

        # shadow
        shadow_rect = pg.Rect(scaled_rect.x + 4, scaled_rect.y + 4, scaled_rect.width, scaled_rect.height)
        pg.draw.rect(self.screen, (0, 0, 0, 50), shadow_rect, border_radius=12)

        draw_gradient_rect(self.screen, scaled_rect, color_top, color_bottom)
        pg.draw.rect(self.screen, ACCENT_COLOR, scaled_rect, 3, border_radius=12)

        text_surf = self.font.render(self.text, True, TEXT_COLOR)
        text_rect = text_surf.get_rect(center=scaled_rect.center)

        shadow = self.font.render(self.text, True, (0, 0, 0))
        self.screen.blit(shadow, (text_rect.x + 2, text_rect.y + 2))
        self.screen.blit(text_surf, text_rect)

        return action


class Slider:
    def __init__(self, x, y, width, screen, min_val=100, max_val=2000, initial_val=500):
        self.x = x
        self.y = y
        self.width = width
        self.screen = screen
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.dragging = False

    def draw(self):
        track_rect = pg.Rect(self.x, self.y, self.width, 6)
        pg.draw.rect(self.screen, (100, 100, 100), track_rect, border_radius=3)

        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        handle_x = self.x + int(ratio * self.width)

        filled_rect = pg.Rect(self.x, self.y, handle_x - self.x, 6)
        pg.draw.rect(self.screen, ACCENT_COLOR, filled_rect, border_radius=3)

        pg.draw.circle(self.screen, ACCENT_COLOR, (handle_x, self.y + 3), 12)
        pg.draw.circle(self.screen, (255, 255, 255), (handle_x, self.y + 3), 8)

    def handle_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            mx, my = event.pos
            ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
            handle_x = self.x + int(ratio * self.width)
            if abs(mx - handle_x) < 15 and abs(my - (self.y + 3)) < 15:
                self.dragging = True
        elif event.type == pg.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pg.MOUSEMOTION and self.dragging:
            mx = event.pos[0]
            ratio = max(0, min(1, (mx - self.x) / self.width))
            self.value = int(self.min_val + ratio * (self.max_val - self.min_val))

    def get_value(self):
        return self.value

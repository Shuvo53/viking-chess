# main.py

import math
import pygame as pg

from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    GAME_NAME,
    BG_MAIN,
    ACCENT_COLOR,
    TEXT_SECONDARY,
)
from utils import draw_text_with_shadow, load_piece_images, play_sound
from ui import EnhancedButton
from game import game_window, game_window as start_game  # alias


def main():
    pg.init()
    pg.mixer.init()
    screen = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pg.display.set_caption(GAME_NAME)

    # load piece images once
    load_piece_images()

    clock = pg.time.Clock()
    running = True

    while running:
        dt = clock.tick(60) / 1000.0
        screen.fill(BG_MAIN)

        mouse_clicked = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True

        # simple moving circles as background accent
        t = pg.time.get_ticks() / 1000.0
        for i in range(3):
            offset = int(20 * math.sin(t + i))
            pg.draw.circle(screen, (70, 70, 90, 30), (100 + i * 50, 200 + offset), 40 + i * 10)
            pg.draw.circle(screen, (70, 70, 90, 30), (WINDOW_WIDTH - 100 - i * 50, 600 + offset), 40 + i * 10)

        title_font = pg.font.SysFont("Arial", 72, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 28)

        draw_text_with_shadow(screen, "VIKINGS CHESS", title_font, (280, 100), ACCENT_COLOR, 4)
        draw_text_with_shadow(screen, "Strategic Board Game", subtitle_font, (420, 180), TEXT_SECONDARY)

        btn_font = pg.font.SysFont("Arial", 26, bold=True)

        pvp_btn = EnhancedButton(450, 350, "Player vs Player", screen, btn_font, 350, 75)
        pvai_btn = EnhancedButton(450, 445, "Player vs AI", screen, btn_font, 350, 75)
        aivai_btn = EnhancedButton(450, 540, "AI vs AI", screen, btn_font, 350, 75)
        exit_btn = EnhancedButton(450, 635, "Exit", screen, btn_font, 350, 65)

        if pvp_btn.draw(mouse_clicked):
            play_sound("sounds/click_1.wav")
            game_window(screen, mode=0)
        if pvai_btn.draw(mouse_clicked):
            play_sound("sounds/click_1.wav")
            # default AI level 3
            game_window(screen, mode=1, difficulty_p1=3)
        if aivai_btn.draw(mouse_clicked):
            play_sound("sounds/click_1.wav")
            # attacker AI 3, defender AI 3
            game_window(screen, mode=2, difficulty_p1=3, difficulty_p2=3)
        if exit_btn.draw(mouse_clicked):
            running = False

        pg.display.update()

    pg.quit()


if __name__ == "__main__":
    print("=" * 60)
    print(" VIKINGS CHESS - Modular Edition")
    print(" Run: python main.py")
    print("=" * 60)
    main()

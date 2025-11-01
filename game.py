# game.py

import time
import math
import pygame as pg

from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    BG_MAIN,
    BG_PANEL,
    ACCENT_COLOR,
    TEXT_SECONDARY,
    ATTACKER_PIECE_COLOR,
    DEFENDER_PIECE_COLOR,
    KING_PIECE_COLOR,
    BOARD_LEFT,
    BOARD_TOP,
    CELL_WIDTH,
    CELL_HEIGHT,
    VALID_MOVE_INDICATOR_RADIUS,
    ACCENT_DARK,
    CLICK_SOUND,
    MOVE_SOUND,
    KILL_SOUND,
    WIN_SOUND,
    LOSE_SOUND,
)
from utils import draw_text_with_shadow, play_sound
from ui import EnhancedButton, Slider
from board import ChessBoard
from game_state import (
    reset_state,
    All_pieces,
    Attacker_pieces,
    Defender_pieces,
    selected_piece,
    show_valid_list,
)
from ai_engine import AIManager
from pieces import Piece  # for isinstance checks if needed


class GameManager:
    def __init__(self, screen, board, mode, diff_p1=3, diff_p2=3, size=9):
        self.screen = screen
        self.board = board
        self.mode = mode  # 0=pvp, 1=pvai, 2=aivai
        self.diff_p1 = diff_p1
        self.diff_p2 = diff_p2
        self.board_size = size

        self.turn = False  # False = attackers, True = defenders
        self.finish = False
        self.winner = ""
        self.last_move = None
        self.move_history = []
        self.clock = pg.time.Clock()

    def is_valid_piece_for_turn(self, piece):
        if self.turn:
            return piece.piece_type in ("d", "k")
        return piece.piece_type == "a"

    def get_piece_at(self, row, col):
        for p in All_pieces:
            if p.row == row and p.col == col:
                return p
        return None

    def find_valid_moves(self, piece):
        moves = []
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        for dr, dc in dirs:
            r, c = piece.row, piece.col

            if piece.piece_type == "k":
                nr, nc = r + dr, c + dc
                if self._is_valid_move(piece, nr, nc):
                    moves.append((nr, nc))
            else:
                while True:
                    r += dr
                    c += dc
                    if not self._is_valid_move(piece, r, c):
                        break
                    moves.append((r, c))
                    if self.get_piece_at(r, c):
                        break
        return moves

    def _is_valid_move(self, piece, row, col):
        if row < 0 or row >= self.board.rows or col < 0 or col >= self.board.columns:
            return False

        # occupied
        if self.get_piece_at(row, col):
            return False

        mid = self.board.rows // 2
        # center throne only king
        if piece.piece_type != "k" and row == mid and col == mid:
            return False

        # corners only king
        corners = [
            (0, 0),
            (0, self.board.columns - 1),
            (self.board.rows - 1, 0),
            (self.board.rows - 1, self.board.columns - 1),
        ]
        if piece.piece_type != "k" and (row, col) in corners:
            return False

        return True

    def move_piece(self, piece, new_row, new_col, animated=False):
        old_row, old_col = piece.row, piece.col

        if animated:
            piece.start_animation(old_row, old_col, new_row, new_col)

            # animate
            while piece.animating:
                dt = self.clock.tick(60) / 1000.0
                piece.update_animation(dt)

                self.screen.fill(BG_MAIN)
                self.draw_ui()
                self.board.draw_empty((old_row, old_col), (new_row, new_col))
                for p in All_pieces:
                    p.draw()
                self._draw_valid_moves()
                pg.display.update()

        piece.row = new_row
        piece.col = new_col
        self.last_move = ((old_row, old_col), (new_row, new_col))
        self.move_history.append(self.last_move)

        self._check_captures(new_row, new_col)
        self._check_win()
        self.turn = not self.turn  # next turn

        play_sound(MOVE_SOUND)

    def _check_captures(self, row, col):
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        moved_piece = self.get_piece_at(row, col)
        mid = self.board.rows // 2

        for dr, dc in dirs:
            tr, tc = row + dr, col + dc
            cr, cc = row + 2 * dr, col + 2 * dc

            target = self.get_piece_at(tr, tc)
            if not target:
                continue

            # king capture separate
            if target.piece_type == "k":
                if self._is_king_captured():
                    self._remove_piece(target)
                    play_sound(KILL_SOUND)
                continue

            if target.piece_type != moved_piece.piece_type:
                # restricted squares count as helper
                is_restricted = (
                    (cr == mid and cc == mid) or
                    (cr == 0 and cc == 0) or
                    (cr == 0 and cc == self.board.columns - 1) or
                    (cr == self.board.rows - 1 and cc == 0) or
                    (cr == self.board.rows - 1 and cc == self.board.columns - 1)
                )

                capture_piece = self.get_piece_at(cr, cc)

                if (capture_piece and capture_piece.piece_type == moved_piece.piece_type) or is_restricted:
                    self._remove_piece(target)
                    play_sound(KILL_SOUND)

    def _is_king_captured(self):
        king = None
        for p in All_pieces:
            if p.piece_type == "k":
                king = p
                break

        if not king:
            return True

        cnt = 0
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            adj = self.get_piece_at(king.row + dr, king.col + dc)
            if adj and adj.piece_type == "a":
                cnt += 1
        return cnt == 4

    def _remove_piece(self, piece):
        if piece in All_pieces:
            All_pieces.remove(piece)
        if piece in Attacker_pieces:
            Attacker_pieces.remove(piece)
        if piece in Defender_pieces:
            Defender_pieces.remove(piece)

    def _check_win(self):
        # king escape
        for p in All_pieces:
            if p.piece_type == "k":
                if (p.row, p.col) in [
                    (0, 0),
                    (0, self.board.columns - 1),
                    (self.board.rows - 1, 0),
                    (self.board.rows - 1, self.board.columns - 1),
                ]:
                    self.finish = True
                    self.winner = "Defenders"
                    return
                break

        # king dead
        king_alive = any(p.piece_type == "k" for p in All_pieces)
        if not king_alive:
            self.finish = True
            self.winner = "Attackers"
            return

        # all attackers gone
        if len(Attacker_pieces) == 0:
            self.finish = True
            self.winner = "Defenders"

    def _draw_valid_moves(self):
        for (r, c) in show_valid_list:
            cx = BOARD_LEFT + c * CELL_WIDTH + CELL_WIDTH // 2
            cy = BOARD_TOP + r * CELL_HEIGHT + CELL_HEIGHT // 2
            pg.draw.circle(self.screen, (50, 205, 50), (cx, cy), VALID_MOVE_INDICATOR_RADIUS)
            pg.draw.circle(self.screen, (255, 255, 255), (cx, cy), VALID_MOVE_INDICATOR_RADIUS - 3)

    def draw_ui(self):
        title_font = pg.font.SysFont("Arial", 36, bold=True)
        info_font = pg.font.SysFont("Arial", 20)

        draw_text_with_shadow(self.screen, "VIKINGS CHESS", title_font, (20, 20), ACCENT_COLOR)

        panel_rect = pg.Rect(BOARD_LEFT + self.board.columns * CELL_WIDTH + 30, BOARD_TOP, 250, 600)
        pg.draw.rect(self.screen, BG_PANEL, panel_rect, border_radius=10)
        pg.draw.rect(self.screen, ACCENT_COLOR, panel_rect, 3, border_radius=10)

        y = panel_rect.y + 20

        if self.mode == 0:
            mode_text = "Player vs Player"
        elif self.mode == 1:
            mode_text = "Player vs AI"
        else:
            mode_text = "AI vs AI"
        draw_text_with_shadow(self.screen, mode_text, info_font, (panel_rect.x + 20, y), ACCENT_COLOR)
        y += 40

        atk_count = len(Attacker_pieces)
        def_count = len([p for p in Defender_pieces if p.piece_type != "k"])
        draw_text_with_shadow(self.screen, f"Attackers: {atk_count}", info_font,
                              (panel_rect.x + 20, y), ATTACKER_PIECE_COLOR)
        y += 30
        draw_text_with_shadow(self.screen, f"Defenders: {def_count}", info_font,
                              (panel_rect.x + 20, y), DEFENDER_PIECE_COLOR)
        y += 30

        king_alive = any(p.piece_type == "k" for p in All_pieces)
        draw_text_with_shadow(self.screen, f"King: {'Alive' if king_alive else 'Captured'}", info_font,
                              (panel_rect.x + 20, y), KING_PIECE_COLOR)
        y += 40

        draw_text_with_shadow(self.screen, f"Moves: {len(self.move_history)}", info_font,
                              (panel_rect.x + 20, y), TEXT_SECONDARY)

    def draw_turn_msg(self, game_started):
        if not game_started or self.finish:
            return
        turn_font = pg.font.SysFont("Arial", 28, bold=True)
        box_rect = pg.Rect(BOARD_LEFT, BOARD_TOP - 50, self.board.columns * CELL_WIDTH, 40)
        color = ATTACKER_PIECE_COLOR if not self.turn else DEFENDER_PIECE_COLOR
        pg.draw.rect(self.screen, BG_PANEL, box_rect, border_radius=8)
        pg.draw.rect(self.screen, color, box_rect, 3, border_radius=8)

        if self.mode == 0:
            msg = "Attacker's Turn" if not self.turn else "Defender's Turn"
        elif self.mode == 1:
            # player = defenders in original
            msg = "Your Turn (Defender)" if not self.turn else f"AI Turn (Level {self.diff_p1})"
        else:
            msg = "Attacker AI" if not self.turn else "Defender AI"

        text_surf = turn_font.render(msg, True, color)
        text_rect = text_surf.get_rect(center=box_rect.center)
        self.screen.blit(text_surf, text_rect)

    def show_finish_screen(self):
        overlay = pg.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        winner_font = pg.font.SysFont("Arial", 72, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 36)

        wt = f"{self.winner} Win!"
        draw_text_with_shadow(self.screen, wt, winner_font, (WINDOW_WIDTH // 2 - 200, WINDOW_HEIGHT // 2 - 100),
                              ACCENT_COLOR, 4)

        moves_text = f"Total Moves: {len(self.move_history)}"
        draw_text_with_shadow(self.screen, moves_text, subtitle_font, (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2),
                              (255, 255, 255), 2)

        if self.winner == "Defenders":
            play_sound(WIN_SOUND)
        else:
            play_sound(LOSE_SOUND)


def game_window(screen, mode, difficulty_p1=3, difficulty_p2=3):
    # reset global state
    reset_state()
    chessboard = ChessBoard(screen)
    chessboard.draw_empty()
    chessboard.init_pieces()

    manager = GameManager(screen, chessboard, mode, difficulty_p1, difficulty_p2)
    bot1 = None
    bot2 = None

    if mode == 1:
        bot1 = AIManager(manager, screen, difficulty_p1)
    elif mode == 2:
        bot1 = AIManager(manager, screen, difficulty_p1)
        bot2 = AIManager(manager, screen, difficulty_p2)

    ai_speed = 500
    slider = None
    if mode == 2:
        slider = Slider(BOARD_LEFT, BOARD_TOP + 580, 300, screen, 100, 2000, ai_speed)

    running = True
    game_started = False
    clock = pg.time.Clock()
    last_ai_time = time.time()

    while running:
        dt = clock.tick(60) / 1000.0
        screen.fill(BG_MAIN)

        btn_font = pg.font.SysFont("Arial", 24)
        mouse_clicked = False

        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                running = False
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
                mx, my = pg.mouse.get_pos()
                if not manager.finish:
                    if mode == 0:
                        _handle_click_on_board(manager, mx, my)
                    elif mode == 1:
                        # player controls defenders (turn == False)
                        if not manager.turn:
                            _handle_click_on_board(manager, mx, my)
            if slider and mode == 2:
                slider.handle_event(event)
                ai_speed = slider.get_value()

        back_btn = EnhancedButton(20, 80, "Back", screen, btn_font, 120, 50)
        new_btn = EnhancedButton(150, 80, "Restart" if game_started else "New Game", screen, btn_font, 140, 50)

        if back_btn.draw(mouse_clicked):
            play_sound(CLICK_SOUND)
            return

        if new_btn.draw(mouse_clicked):
            play_sound(CLICK_SOUND)
            game_started = True
            reset_state()
            chessboard = ChessBoard(screen)
            chessboard.init_pieces()
            manager = GameManager(screen, chessboard, mode, difficulty_p1, difficulty_p2)
            if mode == 1:
                bot1 = AIManager(manager, screen, difficulty_p1)
            elif mode == 2:
                bot1 = AIManager(manager, screen, difficulty_p1)
                bot2 = AIManager(manager, screen, difficulty_p2)
            last_ai_time = time.time()

        highlight_from = None
        highlight_to = None
        if manager.last_move:
            highlight_from, highlight_to = manager.last_move

        chessboard.draw_empty(highlight_from, highlight_to)

        # AI moves
        if game_started and not manager.finish:
            now = time.time()
            if mode == 1 and manager.turn:
                if now - last_ai_time >= ai_speed / 1000.0:
                    bot1.move()
                    last_ai_time = now
            elif mode == 2:
                if now - last_ai_time >= ai_speed / 1000.0:
                    if not manager.turn:
                        bot1.move()
                    else:
                        bot2.move()
                    last_ai_time = now

        # draw pieces
        for p in All_pieces:
            p.update_animation(dt)
            p.draw()

        manager._draw_valid_moves()
        manager.draw_ui()

        if manager.finish:
            manager.show_finish_screen()
        else:
            manager.draw_turn_msg(game_started)

        if slider and mode == 2 and game_started:
            lbl_font = pg.font.SysFont("Arial", 18)
            draw_text_with_shadow(screen, "AI Speed:", lbl_font, (BOARD_LEFT, BOARD_TOP + 555), TEXT_SECONDARY)
            slider.draw()
            draw_text_with_shadow(screen, f"{ai_speed}ms", lbl_font, (BOARD_LEFT + 320, BOARD_TOP + 572), ACCENT_COLOR)

        pg.display.update()


def _handle_click_on_board(manager: GameManager, mx: int, my: int):
    from game_state import selected_piece, show_valid_list

    row = (my - BOARD_TOP) // CELL_HEIGHT
    col = (mx - BOARD_LEFT) // CELL_WIDTH

    if row < 0 or col < 0 or row >= manager.board.rows or col >= manager.board.columns:
        return

    # move
    if selected_piece and (row, col) in show_valid_list:
        manager.move_piece(selected_piece, row, col, animated=True)
        selected_piece.selected = False
        from game_state import selected_piece as sp, show_valid_list as sv
        sp = None
        sv.clear()
        return

    # select
    from game_state import All_pieces as allp, selected_piece as sp, show_valid_list as sv
    if sp:
        sp.selected = False
        sp = None
        sv.clear()

    for piece in allp:
        if piece.row == row and piece.col == col:
            if manager.is_valid_piece_for_turn(piece):
                piece.selected = True
                sv[:] = manager.find_valid_moves(piece)
                from game_state import selected_piece as sp2
                sp2 = piece
                play_sound(CLICK_SOUND)
            break

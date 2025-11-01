import os
import pygame as pg
import random
import numpy as np
import time
import math

numOfmove = 0

WINDOW_HEIGHT = 900
WINDOW_WIDTH = 1200
GAME_NAME = TITLE = "VIKINGS CHESS"
try:
    GAME_ICON = pg.image.load("images/vh.jpg")
    GAME_ICON_resized = pg.image.load("images/vh_resized.jpg")
except:
    GAME_ICON = None
    GAME_ICON_resized = None

MAIN_MENU_TOP_BUTTON_x = 450
MAIN_MENU_TOP_BUTTON_y = 350
BOARD_TOP = 150
BOARD_LEFT = 200
CELL_WIDTH = 60
CELL_HEIGHT = 60
PIECE_RADIUS = 25
VALID_MOVE_INDICATOR_RADIUS = 12

# Enhanced color palette
LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
CORNER_SQUARE = (220, 50, 50)
CENTER_SQUARE = (100, 100, 200)
BG_MAIN = (25, 25, 40)
BG_PANEL = (40, 40, 55)
ACCENT_COLOR = (255, 215, 0)
ACCENT_DARK = (184, 134, 11)
TEXT_COLOR = (255, 255, 255)
TEXT_SECONDARY = (200, 200, 200)
BUTTON_NORMAL = (70, 130, 180)
BUTTON_HOVER = (100, 149, 237)
BUTTON_CLICK = (65, 105, 225)

bg2 = BG_MAIN
red = (255, 0, 0)
black = (0, 0, 0)
golden = (255, 215, 0)
white = (255, 255, 255)
green_neon = (15, 255, 80)

ATTACKER_PIECE_COLOR = (139, 0, 139)
DEFENDER_PIECE_COLOR = (240, 240, 240)
KING_PIECE_COLOR = golden
VALID_MOVE_INDICATOR_COLOR = (50, 205, 50)
BORDER_COLOR = ACCENT_COLOR
HIGHLIGHT_FROM = (255, 255, 0, 100)
HIGHLIGHT_TO = (0, 255, 0, 100)

click_snd = os.path.join("sounds", "click_1.wav")
move_snd_1 = os.path.join("sounds", "move_1.mp3")
kill_snd_1 = os.path.join("sounds", "kill_1.mp3")
win_snd_1 = os.path.join("sounds", "win_1.wav")
lose_snd_1 = os.path.join("sounds", "lose_1.wav")

clicked = False
visualization_speed = 500
animation_speed = 0.15

piece_images = {}

def load_piece_images():
    """Load chess piece images with helpful error messages"""
    global piece_images
    piece_types = {
        'attacker': 'b_pawn.png',
        'defender': 'w_pawn.png',
        'king': 'king.png'
    }
    
    if not os.path.exists("images"):
        print("\n⚠️  WARNING: 'images' folder not found!")
        print("   Create an 'images/' folder and add chess piece images:")
        print("   - b_pawn.png (for attackers)")
        print("   - w_pawn.png (for defenders)")
        print("   - king.png (for king)")
        print("   Game will use colored circles instead.\n")
        return
    
    print("\n📂 Loading piece images...")
    for piece_type, filename in piece_types.items():
        filepath = os.path.join("images", filename)
        try:
            if not os.path.exists(filepath):
                print(f"   ⚠️  {filename} not found")
                continue
                
            img = pg.image.load(filepath)
            img = pg.transform.scale(img, (int(CELL_WIDTH * 0.75), int(CELL_HEIGHT * 0.75)))
            piece_images[piece_type] = img
            print(f"   ✓ Loaded {filename}")
        except Exception as e:
            print(f"   ✗ Error loading {filename}: {e}")
    
    if not piece_images:
        print("   Using colored circles (no images loaded)\n")
    else:
        print("   Images loaded successfully!\n")

def play_sound(sound_file):
    try:
        pg.mixer.Sound.play(pg.mixer.Sound(sound_file))
    except:
        pass

def write_text(text, screen, position, font, color=TEXT_COLOR, new_window=False):
    if new_window:
        screen.fill(bg2)
    txtobj = font.render(text, True, color)
    txtrect = txtobj.get_rect()
    txtrect.topleft = position
    screen.blit(txtobj, txtrect)
    return txtrect

def draw_gradient_rect(screen, rect, color1, color2):
    for i in range(rect.height):
        ratio = i / rect.height
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pg.draw.line(screen, (r, g, b), (rect.x, rect.y + i), (rect.x + rect.width, rect.y + i))

def draw_text_with_shadow(screen, text, font, pos, color=TEXT_COLOR, shadow_offset=2):
    shadow = font.render(text, True, (0, 0, 0))
    text_surf = font.render(text, True, color)
    screen.blit(shadow, (pos[0] + shadow_offset, pos[1] + shadow_offset))
    screen.blit(text_surf, pos)

class Enhanced_button:
    def __init__(self, x, y, text, screen, font, width=250, height=65):
        self.x = x
        self.y = y
        self.text = text
        self.screen = screen
        self.font = font
        self.width = width
        self.height = height

    def draw_button(self, mouse_clicked):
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
            self.height * scale
        )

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
        self.height = 20

    def draw(self):
        track_rect = pg.Rect(self.x, self.y, self.width, 6)
        pg.draw.rect(self.screen, (100, 100, 100), track_rect, border_radius=3)
        
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        handle_x = self.x + int(ratio * self.width)
        
        filled_rect = pg.Rect(self.x, self.y, handle_x - self.x, 6)
        pg.draw.rect(self.screen, ACCENT_COLOR, filled_rect, border_radius=3)
        
        pg.draw.circle(self.screen, ACCENT_COLOR, (handle_x, self.y + 3), 12)
        pg.draw.circle(self.screen, TEXT_COLOR, (handle_x, self.y + 3), 8)

    def handle_event(self, event):
        if event.type == pg.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
            handle_x = self.x + int(ratio * self.width)
            if abs(mouse_x - handle_x) < 15 and abs(mouse_y - (self.y + 3)) < 15:
                self.dragging = True
        elif event.type == pg.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pg.MOUSEMOTION and self.dragging:
            mouse_x = event.pos[0]
            ratio = max(0, min(1, (mouse_x - self.x) / self.width))
            self.value = int(self.min_val + ratio * (self.max_val - self.min_val))

    def get_value(self):
        return self.value

All_pieces = []
Attacker_pieces = []
Defender_pieces = []
selected_piece = False
show_valid_list = []
king_loc = []

def match_specific_global_data():
    global All_pieces, Attacker_pieces, Defender_pieces, selected_piece, show_valid_list, king_loc
    All_pieces = []
    Attacker_pieces = []
    Defender_pieces = []
    selected_piece = False
    show_valid_list = []
    king_loc = []

class Piece:
    def __init__(self, screen, piece_type, row, col):
        self.screen = screen
        self.piece_type = piece_type
        self.row = row
        self.col = col
        self.selected = False
        self.animating = False
        self.anim_start_pos = None
        self.anim_end_pos = None
        self.anim_progress = 0

    def start_animation(self, from_row, from_col, to_row, to_col):
        self.animating = True
        self.anim_start_pos = (from_row, from_col)
        self.anim_end_pos = (to_row, to_col)
        self.anim_progress = 0

    def update_animation(self, dt):
        if self.animating:
            self.anim_progress += dt / animation_speed
            if self.anim_progress >= 1.0:
                self.anim_progress = 1.0
                self.animating = False

    def get_draw_position(self):
        if self.animating and self.anim_start_pos and self.anim_end_pos:
            start_row, start_col = self.anim_start_pos
            end_row, end_col = self.anim_end_pos
            
            t = self.anim_progress
            t = t * t * (3 - 2 * t)
            
            current_row = start_row + (end_row - start_row) * t
            current_col = start_col + (end_col - start_col) * t
            return current_row, current_col
        return self.row, self.col

    def draw_piece(self, screen):
        draw_row, draw_col = self.get_draw_position()
        center_x = BOARD_LEFT + (draw_col * CELL_WIDTH) + (CELL_WIDTH / 2)
        center_y = BOARD_TOP + (draw_row * CELL_HEIGHT) + (CELL_HEIGHT / 2)
        
        if self.piece_type == "a":
            piece_key = 'attacker'
            fallback_color = ATTACKER_PIECE_COLOR
        elif self.piece_type == "d":
            piece_key = 'defender'
            fallback_color = DEFENDER_PIECE_COLOR
        else:
            piece_key = 'king'
            fallback_color = KING_PIECE_COLOR
        
        shadow_offset = 3
        if piece_key in piece_images:
            shadow_surf = pg.Surface((int(CELL_WIDTH * 0.75) + 10, int(CELL_HEIGHT * 0.75) + 10), pg.SRCALPHA)
            pg.draw.circle(shadow_surf, (0, 0, 0, 80), 
                         (shadow_surf.get_width()//2, shadow_surf.get_height()//2), 
                         int(CELL_WIDTH * 0.4))
            shadow_rect = shadow_surf.get_rect(center=(int(center_x + shadow_offset), int(center_y + shadow_offset)))
            screen.blit(shadow_surf, shadow_rect)
        
        if piece_key in piece_images:
            img = piece_images[piece_key]
            img_rect = img.get_rect(center=(int(center_x), int(center_y)))
            screen.blit(img, img_rect)
        else:
            pg.draw.circle(screen, (0, 0, 0, 80), 
                         (int(center_x + shadow_offset), int(center_y + shadow_offset)), PIECE_RADIUS)
            pg.draw.circle(screen, fallback_color, (int(center_x), int(center_y)), PIECE_RADIUS)
            pg.draw.circle(screen, black, (int(center_x), int(center_y)), PIECE_RADIUS, 2)
            pg.draw.circle(screen, (255, 255, 255, 100), 
                         (int(center_x - 8), int(center_y - 8)), PIECE_RADIUS // 3)
        
        if self.selected:
            pg.draw.circle(screen, ACCENT_COLOR, (int(center_x), int(center_y)), PIECE_RADIUS + 8, 4)
            pulse_radius = PIECE_RADIUS + 8 + int(4 * abs(pg.time.get_ticks() % 1000 - 500) / 500)
            pg.draw.circle(screen, (*ACCENT_COLOR, 50), (int(center_x), int(center_y)), pulse_radius, 2)

class ChessBoard:
    def __init__(self, screen, size=9):
        self.screen = screen
        self.rows = size
        self.columns = size

    def draw_empty_board(self, highlight_from=None, highlight_to=None):
        for row in range(self.rows):
            for col in range(self.columns):
                x = BOARD_LEFT + (col * CELL_WIDTH)
                y = BOARD_TOP + (row * CELL_HEIGHT)
                
                if (row == 0 and col == 0) or (row == 0 and col == self.columns-1) or \
                   (row == self.rows-1 and col == 0) or (row == self.rows-1 and col == self.columns-1):
                    color = CORNER_SQUARE
                elif row == self.rows//2 and col == self.columns//2:
                    color = CENTER_SQUARE
                elif (row + col) % 2 == 0:
                    color = LIGHT_SQUARE
                else:
                    color = DARK_SQUARE
                
                pg.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                
                if col == 0:
                    coord_font = pg.font.SysFont("Arial", 12)
                    coord_text = coord_font.render(str(row + 1), True, TEXT_SECONDARY)
                    self.screen.blit(coord_text, (x + 2, y + 2))
                if row == self.rows - 1:
                    coord_font = pg.font.SysFont("Arial", 12)
                    coord_text = coord_font.render(chr(65 + col), True, TEXT_SECONDARY)
                    self.screen.blit(coord_text, (x + CELL_WIDTH - 12, y + CELL_HEIGHT - 15))
        
        if highlight_from:
            self.draw_highlight(highlight_from, HIGHLIGHT_FROM)
        if highlight_to:
            self.draw_highlight(highlight_to, HIGHLIGHT_TO)
        
        border_rect = pg.Rect(BOARD_LEFT-5, BOARD_TOP-5, 
                             self.columns * CELL_WIDTH + 10, self.rows * CELL_HEIGHT + 10)
        pg.draw.rect(self.screen, ACCENT_DARK, border_rect, 8, border_radius=3)
        pg.draw.rect(self.screen, ACCENT_COLOR, border_rect, 4, border_radius=3)

    def draw_highlight(self, pos, color):
        row, col = pos
        x = BOARD_LEFT + (col * CELL_WIDTH)
        y = BOARD_TOP + (row * CELL_HEIGHT)
        
        highlight_surf = pg.Surface((CELL_WIDTH, CELL_HEIGHT), pg.SRCALPHA)
        highlight_surf.fill(color)
        self.screen.blit(highlight_surf, (x, y))
        
        pg.draw.rect(self.screen, color[:3], (x, y, CELL_WIDTH, CELL_HEIGHT), 3)

    def initiate_board_pieces(self):
        """Initialize pieces - BALANCED VERSION with 12 attackers instead of 16"""
        global All_pieces, Attacker_pieces, Defender_pieces, king_loc
        
        All_pieces = []
        Attacker_pieces = []
        Defender_pieces = []
        
        mid = self.rows // 2
        
        # BALANCED: 12 attackers instead of 16 (removed 4 corner pieces)
        attacker_positions = [
            # Top
            (0, 3), (0, 4), (0, 5),
            # Left
            (3, 0), (4, 0), (5, 0),
            # Bottom
            (self.rows-1, 3), (self.rows-1, 4), (self.rows-1, 5),
            # Right
            (3, self.columns-1), (4, self.columns-1), (5, self.columns-1)
            # Removed the 4 pieces that were one step in from edges
        ]
        
        for row, col in attacker_positions:
            piece = Piece(self.screen, "a", row, col)
            All_pieces.append(piece)
            Attacker_pieces.append(piece)
        
        # 8 defenders (unchanged)
        defender_positions = [
            (mid-1, mid), (mid, mid-1), (mid, mid+1), (mid+1, mid),
            (mid-2, mid), (mid, mid-2), (mid, mid+2), (mid+2, mid)
        ]
        
        for row, col in defender_positions:
            piece = Piece(self.screen, "d", row, col)
            All_pieces.append(piece)
            Defender_pieces.append(piece)
        
        king = Piece(self.screen, "k", mid, mid)
        All_pieces.append(king)
        Defender_pieces.append(king)
        king_loc = [mid, mid]

class Game_manager:
    def __init__(self, screen, chessboard, mode, difficulty_p1=3, difficulty_p2=3, size=9):
        self.screen = screen
        self.board = chessboard
        self.mode = mode
        self.difficulty_p1 = difficulty_p1
        self.difficulty_p2 = difficulty_p2
        self.board_size = size
        self.turn = False
        self.finish = False
        self.winner = ""
        self.last_move = None
        self.move_history = []
        self.clock = pg.time.Clock()

    def mouse_click_analyzer(self, mx, my):
        global selected_piece, show_valid_list

        clicked_row = (my - BOARD_TOP) // CELL_HEIGHT
        clicked_col = (mx - BOARD_LEFT) // CELL_WIDTH

        if clicked_row < 0 or clicked_row >= self.board.rows or \
           clicked_col < 0 or clicked_col >= self.board.columns:
            return

        if selected_piece and [clicked_row, clicked_col] in show_valid_list:
            self.move_piece(selected_piece, clicked_row, clicked_col, animated=True)
            selected_piece.selected = False
            selected_piece = False
            show_valid_list = []
            return

        if selected_piece:
            selected_piece.selected = False
            selected_piece = False
            show_valid_list = []

        for piece in All_pieces:
            if piece.row == clicked_row and piece.col == clicked_col:
                if self.is_valid_piece_for_turn(piece):
                    piece.selected = True
                    selected_piece = piece
                    show_valid_list = self.find_valid_moves(piece)
                    play_sound(click_snd)
                break

    def is_valid_piece_for_turn(self, piece):
        if self.turn:
            return piece.piece_type in ["d", "k"]
        else:
            return piece.piece_type == "a"

    def find_valid_moves(self, piece):
        valid_moves = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        for dr, dc in directions:
            row, col = piece.row, piece.col
            
            if piece.piece_type == "k":
                new_row, new_col = row + dr, col + dc
                if self.is_valid_move(piece, new_row, new_col):
                    valid_moves.append([new_row, new_col])
            else:
                while True:
                    row += dr
                    col += dc
                    if not self.is_valid_move(piece, row, col):
                        break
                    valid_moves.append([row, col])
                    if self.get_piece_at(row, col):
                        break

        return valid_moves

    def is_valid_move(self, piece, row, col):
        """FIXED: Now properly blocks corners for non-king pieces"""
        if row < 0 or row >= self.board.rows or col < 0 or col >= self.board.columns:
            return False

        target_piece = self.get_piece_at(row, col)
        if target_piece:
            return False

        mid = self.board.rows // 2
        
        # Center throne - only king can occupy
        if piece.piece_type != "k" and row == mid and col == mid:
            return False
        
        # FIXED: Corner thrones - only king can occupy
        is_corner = (row == 0 and col == 0) or \
                    (row == 0 and col == self.board.columns-1) or \
                    (row == self.board.rows-1 and col == 0) or \
                    (row == self.board.rows-1 and col == self.board.columns-1)
        
        if piece.piece_type != "k" and is_corner:
            return False  # Block attackers and defenders from corners!

        return True

    def get_piece_at(self, row, col):
        for piece in All_pieces:
            if piece.row == row and piece.col == col:
                return piece
        return None

    def move_piece(self, piece, new_row, new_col, animated=False):
        old_row, old_col = piece.row, piece.col
        
        if animated:
            piece.start_animation(old_row, old_col, new_row, new_col)
            
            start_time = time.time()
            while piece.animating:
                dt = self.clock.tick(60) / 1000.0
                piece.update_animation(dt)
                
                self.screen.fill(bg2)
                self.draw_game_ui()
                self.board.draw_empty_board(
                    highlight_from=(old_row, old_col),
                    highlight_to=(new_row, new_col)
                )
                
                for p in All_pieces:
                    p.draw_piece(self.screen)
                
                self.show_valid_moves()
                pg.display.update()
        
        piece.row = new_row
        piece.col = new_col
        self.last_move = [(old_row, old_col), (new_row, new_col)]
        self.move_history.append(self.last_move)
        
        self.check_captures(new_row, new_col)
        self.check_win_conditions()
        self.turn = not self.turn
        
        play_sound(move_snd_1)

    def check_captures(self, row, col):
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        moved_piece = self.get_piece_at(row, col)
        
        for dr, dc in directions:
            target_row, target_col = row + dr, col + dc
            capture_row, capture_col = row + 2*dr, col + 2*dc
            
            target_piece = self.get_piece_at(target_row, target_col)
            if not target_piece:
                continue
                
            if target_piece.piece_type == "k":
                if self.check_king_capture():
                    self.remove_piece(target_piece)
                    play_sound(kill_snd_1)
                continue
            
            if target_piece.piece_type != moved_piece.piece_type:
                capture_piece = self.get_piece_at(capture_row, capture_col)
                
                mid = self.board.rows // 2
                is_restricted = (capture_row == mid and capture_col == mid) or \
                               (capture_row == 0 and capture_col == 0) or \
                               (capture_row == 0 and capture_col == self.board.columns-1) or \
                               (capture_row == self.board.rows-1 and capture_col == 0) or \
                               (capture_row == self.board.rows-1 and capture_col == self.board.columns-1)
                
                if (capture_piece and capture_piece.piece_type == moved_piece.piece_type) or is_restricted:
                    self.remove_piece(target_piece)
                    play_sound(kill_snd_1)

    def check_king_capture(self):
        king = None
        for piece in All_pieces:
            if piece.piece_type == "k":
                king = piece
                break
        
        if not king:
            return False
        
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        attacker_count = 0
        
        for dr, dc in directions:
            adj_row, adj_col = king.row + dr, king.col + dc
            adj_piece = self.get_piece_at(adj_row, adj_col)
            if adj_piece and adj_piece.piece_type == "a":
                attacker_count += 1
        
        return attacker_count == 4

    def remove_piece(self, piece):
        if piece in All_pieces:
            All_pieces.remove(piece)
        if piece in Attacker_pieces:
            Attacker_pieces.remove(piece)
        if piece in Defender_pieces:
            Defender_pieces.remove(piece)

    def check_win_conditions(self):
        for piece in All_pieces:
            if piece.piece_type == "k":
                if (piece.row == 0 and piece.col == 0) or \
                   (piece.row == 0 and piece.col == self.board.columns-1) or \
                   (piece.row == self.board.rows-1 and piece.col == 0) or \
                   (piece.row == self.board.rows-1 and piece.col == self.board.columns-1):
                    self.finish = True
                    self.winner = "Defenders"
                    return
                break
        
        king_alive = False
        for piece in All_pieces:
            if piece.piece_type == "k":
                king_alive = True
                break
        
        if not king_alive:
            self.finish = True
            self.winner = "Attackers"
            return
        
        if len(Attacker_pieces) == 0:
            self.finish = True
            self.winner = "Defenders"

    def show_valid_moves(self):
        for move in show_valid_list:
            center_x = BOARD_LEFT + (move[1] * CELL_WIDTH) + (CELL_WIDTH / 2)
            center_y = BOARD_TOP + (move[0] * CELL_HEIGHT) + (CELL_HEIGHT / 2)
            
            for i in range(3):
                alpha = 50 - i * 15
                pg.draw.circle(self.screen, (*VALID_MOVE_INDICATOR_COLOR, alpha),
                             (int(center_x), int(center_y)), VALID_MOVE_INDICATOR_RADIUS + i * 2)
            
            pg.draw.circle(self.screen, VALID_MOVE_INDICATOR_COLOR,
                         (int(center_x), int(center_y)), VALID_MOVE_INDICATOR_RADIUS)
            pg.draw.circle(self.screen, white,
                         (int(center_x), int(center_y)), VALID_MOVE_INDICATOR_RADIUS - 3)

    def draw_game_ui(self):
        title_font = pg.font.SysFont("Arial", 36, bold=True)
        info_font = pg.font.SysFont("Arial", 20)
        
        draw_text_with_shadow(self.screen, "VIKINGS CHESS", title_font, (20, 20), ACCENT_COLOR)
        
        panel_rect = pg.Rect(BOARD_LEFT + self.board.columns * CELL_WIDTH + 30, BOARD_TOP, 250, 600)
        pg.draw.rect(self.screen, BG_PANEL, panel_rect, border_radius=10)
        pg.draw.rect(self.screen, ACCENT_COLOR, panel_rect, 3, border_radius=10)
        
        y_offset = panel_rect.y + 20
        
        if self.mode == 0:
            mode_text = "Player vs Player"
        elif self.mode == 1:
            mode_text = "Player vs AI"
        else:
            mode_text = "AI vs AI"
        
        draw_text_with_shadow(self.screen, mode_text, info_font, (panel_rect.x + 20, y_offset), ACCENT_COLOR)
        y_offset += 40
        
        if self.mode == 2:
            attacker_label = f"Attacker: AI Level {self.difficulty_p1}"
            defender_label = f"Defender: AI Level {self.difficulty_p2}"
            
            draw_text_with_shadow(self.screen, attacker_label, info_font, 
                                (panel_rect.x + 20, y_offset), ATTACKER_PIECE_COLOR)
            y_offset += 30
            draw_text_with_shadow(self.screen, defender_label, info_font, 
                                (panel_rect.x + 20, y_offset), DEFENDER_PIECE_COLOR)
            y_offset += 40
        
        attacker_count = len(Attacker_pieces)
        defender_count = len([p for p in Defender_pieces if p.piece_type != "k"])
        
        draw_text_with_shadow(self.screen, f"Attackers: {attacker_count}", info_font, 
                            (panel_rect.x + 20, y_offset), ATTACKER_PIECE_COLOR)
        y_offset += 30
        draw_text_with_shadow(self.screen, f"Defenders: {defender_count}", info_font, 
                            (panel_rect.x + 20, y_offset), DEFENDER_PIECE_COLOR)
        y_offset += 30
        
        king_alive = any(p.piece_type == "k" for p in All_pieces)
        king_status = "Alive" if king_alive else "Captured"
        draw_text_with_shadow(self.screen, f"King: {king_status}", info_font, 
                            (panel_rect.x + 20, y_offset), KING_PIECE_COLOR)
        y_offset += 50
        
        draw_text_with_shadow(self.screen, f"Moves: {len(self.move_history)}", info_font, 
                            (panel_rect.x + 20, y_offset), TEXT_SECONDARY)

    def turn_msg(self, game_started):
        if not game_started or self.finish:
            return
        
        turn_font = pg.font.SysFont("Arial", 28, bold=True)
        
        if self.mode == 0:
            msg = "Attacker's Turn" if not self.turn else "Defender's Turn"
            color = ATTACKER_PIECE_COLOR if not self.turn else DEFENDER_PIECE_COLOR
        elif self.mode == 1:
            msg = "Your Turn (Defender)" if not self.turn else f"AI's Turn (Level {self.difficulty_p1})"
            color = DEFENDER_PIECE_COLOR if not self.turn else ATTACKER_PIECE_COLOR
        else:
            if not self.turn:
                msg = f"Attacker's Turn (AI Level {self.difficulty_p1})"
                color = ATTACKER_PIECE_COLOR
            else:
                msg = f"Defender's Turn (AI Level {self.difficulty_p2})"
                color = DEFENDER_PIECE_COLOR
        
        box_rect = pg.Rect(BOARD_LEFT, BOARD_TOP - 50, self.board.columns * CELL_WIDTH, 40)
        pg.draw.rect(self.screen, BG_PANEL, box_rect, border_radius=8)
        pg.draw.rect(self.screen, color, box_rect, 3, border_radius=8)
        
        text_surf = turn_font.render(msg, True, color)
        text_rect = text_surf.get_rect(center=box_rect.center)
        self.screen.blit(text_surf, text_rect)

    def match_finished(self):
        overlay = pg.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        winner_font = pg.font.SysFont("Arial", 72, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 36)
        
        winner_text = f"{self.winner} Win!"
        draw_text_with_shadow(self.screen, winner_text, winner_font, 
                            (WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 100), ACCENT_COLOR, 4)
        
        moves_text = f"Total Moves: {len(self.move_history)}"
        draw_text_with_shadow(self.screen, moves_text, subtitle_font, 
                            (WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2), TEXT_COLOR, 2)
        
        play_sound(win_snd_1 if self.winner == "Defenders" else lose_snd_1)

class AI_manager:
    def __init__(self, manager, screen, difficulty=3):
        self.manager = manager
        self.screen = screen
        self.difficulty = difficulty
        self.search_depth = self.get_search_depth()
        self.nodes_searched = 0

    def get_search_depth(self):
        """Map difficulty level to minimax search depth - OPTIMIZED for playability"""
        depth_map = {
            1: 1,   # Depth 1 - Very fast, weak
            2: 2,   # Depth 2 - Fast, basic
            3: 3,   # Depth 3 - Medium speed, good
            4: 3,   # Depth 3 with less randomness
            5: 4    # Depth 4 - Slower but strong (was 10, too slow!)
        }
        return depth_map.get(self.difficulty, 2)

    def move(self):
        """Make AI move - uses simple evaluation for speed"""
        self.nodes_searched = 0
        
        # For difficulty 1-2, use simple greedy search (much faster!)
        if self.difficulty <= 2:
            best_move = self.find_best_move_simple()
        else:
            # For difficulty 3+, use minimax
            best_move = self.find_best_move_minimax()
        
        if best_move:
            piece, new_row, new_col = best_move
            if self.difficulty >= 3:
                print(f"AI Level {self.difficulty} (depth {self.search_depth}) searched {self.nodes_searched} nodes")
            self.manager.move_piece(piece, new_row, new_col, animated=True)

    def find_best_move_simple(self):
        """Fast greedy search without minimax - for levels 1-2"""
        best_score = float('-inf')
        best_move = None
        
        pieces = Attacker_pieces[:] if not self.manager.turn else Defender_pieces[:]
        
        for piece in pieces:
            valid_moves = self.manager.find_valid_moves(piece)
            for move in valid_moves:
                score = self.evaluate_move_simple(piece, move[0], move[1])
                
                if score > best_score:
                    best_score = score
                    best_move = (piece, move[0], move[1])
        
        return best_move
    
    def evaluate_move_simple(self, piece, row, col):
        """Simple fast evaluation for greedy search"""
        score = 0
        
        if piece.piece_type == "k":
            corners = [(0, 0), (0, self.manager.board.columns-1),
                      (self.manager.board.rows-1, 0), 
                      (self.manager.board.rows-1, self.manager.board.columns-1)]
            min_dist = min([abs(row - cr) + abs(col - cc) for cr, cc in corners])
            score += (20 - min_dist) * 10
        elif piece.piece_type == "a":
            king_row, king_col = 0, 0
            for p in All_pieces:
                if p.piece_type == "k":
                    king_row, king_col = p.row, p.col
                    break
            dist_to_king = abs(row - king_row) + abs(col - king_col)
            score += (20 - dist_to_king) * 5
        else:
            king_row, king_col = 0, 0
            for p in All_pieces:
                if p.piece_type == "k":
                    king_row, king_col = p.row, p.col
                    break
            dist_to_king = abs(row - king_row) + abs(col - king_col)
            score += 50 if dist_to_king <= 2 else 0
        
        randomness = max(0, (6 - self.difficulty) * 10)
        score += random.randint(-randomness, randomness)
        
        return score

    def find_best_move_minimax(self):
        """FIXED: Now actually uses minimax with proper depth!"""
        best_score = float('-inf')
        best_move = None
        alpha = float('-inf')
        beta = float('inf')
        
        pieces = Attacker_pieces[:] if not self.manager.turn else Defender_pieces[:]
        
        # Try each piece and each valid move
        for piece in pieces:
            valid_moves = self.manager.find_valid_moves(piece)
            for move in valid_moves:
                # Simulate the move
                old_row, old_col = piece.row, piece.col
                target_piece = self.manager.get_piece_at(move[0], move[1])
                
                piece.row, piece.col = move[0], move[1]
                
                # Search with minimax (depth - 1 because we just made a move)
                score = self.minimax(self.search_depth - 1, alpha, beta, False, not self.manager.turn)
                
                # Undo the move
                piece.row, piece.col = old_row, old_col
                
                if score > best_score:
                    best_score = score
                    best_move = (piece, move[0], move[1])
                
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
        
        return best_move

    def minimax(self, depth, alpha, beta, maximizing, is_attacker_turn):
        """Real minimax algorithm with alpha-beta pruning"""
        self.nodes_searched += 1
        
        # Safety: Stop if searched too many nodes (prevent freeze)
        if self.nodes_searched > 10000:
            return self.evaluate_position()
        
        # Base case: depth 0 or game over
        if depth == 0 or self.manager.finish:
            return self.evaluate_position()
        
        pieces = Attacker_pieces[:] if is_attacker_turn else Defender_pieces[:]
        
        # Limit pieces checked at deeper levels for speed
        if depth <= 1 and len(pieces) > 6:
            pieces = pieces[:6]  # Only check first 6 pieces at depth 1
        
        if maximizing:
            max_eval = float('-inf')
            for piece in pieces:
                valid_moves = self.manager.find_valid_moves(piece)
                for move in valid_moves:
                    # Simulate move
                    old_row, old_col = piece.row, piece.col
                    piece.row, piece.col = move[0], move[1]
                    
                    # Recurse
                    eval = self.minimax(depth - 1, alpha, beta, False, not is_attacker_turn)
                    
                    # Undo move
                    piece.row, piece.col = old_row, old_col
                    
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha:
                        break  # Beta cutoff
            return max_eval
        else:
            min_eval = float('inf')
            for piece in pieces:
                valid_moves = self.manager.find_valid_moves(piece)
                for move in valid_moves:
                    # Simulate move
                    old_row, old_col = piece.row, piece.col
                    piece.row, piece.col = move[0], move[1]
                    
                    # Recurse
                    eval = self.minimax(depth - 1, alpha, beta, True, not is_attacker_turn)
                    
                    # Undo move
                    piece.row, piece.col = old_row, old_col
                    
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha:
                        break  # Alpha cutoff
            return min_eval

    def evaluate_position(self):
        """Evaluate the current board position"""
        score = 0
        
        # Piece count advantage
        attacker_count = len(Attacker_pieces)
        defender_count = len([p for p in Defender_pieces if p.piece_type != "k"])
        
        score += (attacker_count - defender_count) * 50
        
        # Find king
        king = None
        for piece in All_pieces:
            if piece.piece_type == "k":
                king = piece
                break
        
        if not king:
            return 10000 if not self.manager.turn else -10000  # King captured
        
        # King distance to corners (defenders want lower, attackers want higher)
        corners = [(0, 0), (0, self.manager.board.columns-1),
                  (self.manager.board.rows-1, 0), 
                  (self.manager.board.rows-1, self.manager.board.columns-1)]
        min_dist = min([abs(king.row - cr) + abs(king.col - cc) for cr, cc in corners])
        
        score -= min_dist * 30  # Closer to corner is good for defenders
        
        # Attacker proximity to king
        total_attacker_dist = 0
        for attacker in Attacker_pieces:
            dist = abs(attacker.row - king.row) + abs(attacker.col - king.col)
            total_attacker_dist += dist
        
        if len(Attacker_pieces) > 0:
            avg_attacker_dist = total_attacker_dist / len(Attacker_pieces)
            score += (20 - avg_attacker_dist) * 20  # Closer attackers is bad for defenders
        
        # Defender protection of king
        defender_near_king = 0
        for defender in Defender_pieces:
            if defender.piece_type != "k":
                dist = abs(defender.row - king.row) + abs(defender.col - king.col)
                if dist <= 2:
                    defender_near_king += 1
        
        score -= defender_near_king * 25  # More defenders near king is good
        
        # Add small randomness based on difficulty (lower = more random)
        randomness = max(0, (6 - self.difficulty) * 5)
        score += random.randint(-randomness, randomness)
        
        # If evaluating from attacker's perspective, flip score
        if self.manager.turn:  # Defender's turn, they're maximizing
            return -score
        else:  # Attacker's turn, they're maximizing
            return score

def game_window(screen, mode, difficulty_p1=3, difficulty_p2=3):
    global visualization_speed
    
    match_specific_global_data()
    chessboard = ChessBoard(screen)
    chessboard.draw_empty_board()
    chessboard.initiate_board_pieces()
    manager = Game_manager(screen, chessboard, mode, difficulty_p1, difficulty_p2)
    
    bot1 = None
    bot2 = None
    
    if mode == 1:
        bot1 = AI_manager(manager, screen, difficulty_p1)
    elif mode == 2:
        bot1 = AI_manager(manager, screen, difficulty_p1)
        bot2 = AI_manager(manager, screen, difficulty_p2)

    speed_slider = None
    if mode == 2:
        speed_slider = Slider(BOARD_LEFT, BOARD_TOP + 580, 300, screen, 100, 2000, visualization_speed)

    tafle = True
    game_started = False
    clock = pg.time.Clock()
    last_ai_move_time = time.time()
    
    while tafle:
        dt = clock.tick(60) / 1000.0
        
        screen.fill(bg2)
        
        btn_font = pg.font.SysFont("Arial", 24)
        
        mouse_clicked = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    tafle = False
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
                msx, msy = pg.mouse.get_pos()
                if not manager.finish:
                    if mode == 0:
                        manager.mouse_click_analyzer(msx, msy)
                    elif mode == 1:
                        if not manager.turn:
                            manager.mouse_click_analyzer(msx, msy)
            
            if speed_slider and mode == 2:
                speed_slider.handle_event(event)
                visualization_speed = speed_slider.get_value()
        
        backbtn = Enhanced_button(20, 80, "Back", screen, btn_font, 120, 50)
        newgamebtn = Enhanced_button(150, 80, "Restart" if game_started else "New Game", screen, btn_font, 140, 50)

        if backbtn.draw_button(mouse_clicked):
            play_sound(click_snd)
            return

        if newgamebtn.draw_button(mouse_clicked):
            play_sound(click_snd)
            last_board = manager.board_size
            game_started = True
            match_specific_global_data()
            chessboard = ChessBoard(screen, last_board)
            chessboard.draw_empty_board()
            chessboard.initiate_board_pieces()
            manager = Game_manager(screen, chessboard, mode, difficulty_p1, difficulty_p2, last_board)
            if mode == 1:
                bot1 = AI_manager(manager, screen, difficulty_p1)
            elif mode == 2:
                bot1 = AI_manager(manager, screen, difficulty_p1)
                bot2 = AI_manager(manager, screen, difficulty_p2)
            last_ai_move_time = time.time()

        highlight_from = None
        highlight_to = None
        if manager.last_move:
            highlight_from = manager.last_move[0]
            highlight_to = manager.last_move[1]
        
        chessboard.draw_empty_board(highlight_from, highlight_to)

        if game_started and not manager.finish:
            current_time = time.time()
            if mode == 1 and manager.turn:
                if current_time - last_ai_move_time >= visualization_speed / 1000.0:
                    bot1.move()
                    last_ai_move_time = current_time
            elif mode == 2:
                if current_time - last_ai_move_time >= visualization_speed / 1000.0:
                    if not manager.turn:
                        bot1.move()
                    else:
                        bot2.move()
                    last_ai_move_time = current_time

        for piece in All_pieces:
            piece.update_animation(dt)
            piece.draw_piece(screen)

        manager.show_valid_moves()
        manager.draw_game_ui()
        
        if manager.finish:
            manager.match_finished()
        else:
            manager.turn_msg(game_started)

        if speed_slider and mode == 2 and game_started:
            slider_label_font = pg.font.SysFont("Arial", 18)
            draw_text_with_shadow(screen, "AI Speed:", slider_label_font, 
                                (BOARD_LEFT, BOARD_TOP + 555), TEXT_SECONDARY)
            speed_slider.draw()
            speed_text = f"{visualization_speed}ms"
            draw_text_with_shadow(screen, speed_text, slider_label_font, 
                                (BOARD_LEFT + 320, BOARD_TOP + 572), ACCENT_COLOR)
        
        pg.display.update()

def difficulty_selection_screen(screen, mode):
    selecting = True
    
    while selecting:
        screen.fill(BG_MAIN)
        
        for i in range(5):
            pg.draw.circle(screen, (*ACCENT_DARK, 20), (WINDOW_WIDTH - 100, 100 + i * 150), 80 + i * 20)
        
        title_font = pg.font.SysFont("Arial", 48, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 24)
        desc_font = pg.font.SysFont("Arial", 18)
        
        if mode == 1:
            title = "Select AI Difficulty"
            subtitle = "Choose your opponent's strength"
        else:
            title = "Select Attacker AI Level"
            subtitle = "AI 1 will play as Attackers"
        
        draw_text_with_shadow(screen, title, title_font, (300, 80), ACCENT_COLOR, 3)
        draw_text_with_shadow(screen, subtitle, subtitle_font, (350, 140), TEXT_SECONDARY)
        
        difficulty_info = {
            1: ("Beginner", "Random play, instant", (100, 200, 100)),
            2: ("Intermediate", "Basic strategy, fast", (150, 200, 150)),
            3: ("Advanced", "Smart AI, depth 3", (200, 200, 100)),
            4: ("Expert", "Strong tactics, depth 3+", (255, 150, 100)),
            5: ("Master", "Best AI, depth 4", (255, 100, 100))
        }
        
        diff_buttons = []
        y_start = 220
        for i in range(1, 6):
            btn = Enhanced_button(400, y_start + (i-1)*90, f"Level {i}", screen, 
                                subtitle_font, 400, 70)
            diff_buttons.append(btn)
            
            name, desc, color = difficulty_info[i]
            info_font = pg.font.SysFont("Arial", 16)
            draw_text_with_shadow(screen, name, info_font, (820, y_start + (i-1)*90 + 15), color)
            draw_text_with_shadow(screen, desc, desc_font, (820, y_start + (i-1)*90 + 35), TEXT_SECONDARY)
        
        back_btn = Enhanced_button(400, 700, "Back", screen, subtitle_font, 400, 60)
        
        mouse_clicked = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return None
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    return None
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
        
        for i, btn in enumerate(diff_buttons):
            if btn.draw_button(mouse_clicked):
                play_sound(click_snd)
                pg.time.wait(100)
                difficulty = i + 1
                if mode == 1:
                    return difficulty
                else:
                    return difficulty_selection_ai2(screen, difficulty)
        
        if back_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            pg.time.wait(100)
            return None
        
        pg.display.update()

def difficulty_selection_ai2(screen, difficulty1):
    selecting = True
    
    while selecting:
        screen.fill(BG_MAIN)
        
        title_font = pg.font.SysFont("Arial", 48, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 24)
        info_font = pg.font.SysFont("Arial", 20)
        
        draw_text_with_shadow(screen, "Select Defender AI Level", title_font, (270, 80), ACCENT_COLOR, 3)
        draw_text_with_shadow(screen, f"Attacker AI: Level {difficulty1}", subtitle_font, 
                            (380, 140), ATTACKER_PIECE_COLOR)
        draw_text_with_shadow(screen, "AI 2 will play as Defenders", subtitle_font, 
                            (350, 170), TEXT_SECONDARY)
        
        difficulty_info = {
            1: ("Beginner", "Random play, instant", (100, 200, 100)),
            2: ("Intermediate", "Basic strategy, fast", (150, 200, 150)),
            3: ("Advanced", "Smart AI, depth 3", (200, 200, 100)),
            4: ("Expert", "Strong tactics, depth 3+", (255, 150, 100)),
            5: ("Master", "Best AI, depth 4", (255, 100, 100))
        }
        
        diff_buttons = []
        y_start = 240
        for i in range(1, 6):
            btn = Enhanced_button(400, y_start + (i-1)*80, f"Level {i}", screen, 
                                subtitle_font, 400, 60)
            diff_buttons.append(btn)
            
            name, desc, color = difficulty_info[i]
            desc_font = pg.font.SysFont("Arial", 16)
            draw_text_with_shadow(screen, name, info_font, (820, y_start + (i-1)*80 + 12), color)
            draw_text_with_shadow(screen, desc, desc_font, (820, y_start + (i-1)*80 + 32), TEXT_SECONDARY)
        
        back_btn = Enhanced_button(400, 700, "Back", screen, subtitle_font, 400, 60)
        
        mouse_clicked = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                return None
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    return None
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
        
        for i, btn in enumerate(diff_buttons):
            if btn.draw_button(mouse_clicked):
                play_sound(click_snd)
                pg.time.wait(100)
                return (difficulty1, i + 1)
        
        if back_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            pg.time.wait(100)
            return None
        
        pg.display.update()

def main():
    pg.init()
    load_piece_images()
    
    screen = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pg.display.set_caption(GAME_NAME)
    if GAME_ICON:
        pg.display.set_icon(GAME_ICON)

    game_on = True
    clock = pg.time.Clock()

    while game_on:
        clock.tick(60)
        
        mouse_clicked = False
        for event in pg.event.get():
            if event.type == pg.QUIT:
                game_on = False
                pg.quit()
                return
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True

        screen.fill(BG_MAIN)
        
        time_val = pg.time.get_ticks() / 1000.0
        for i in range(3):
            offset = int(20 * math.sin(time_val + i))
            pg.draw.circle(screen, (*ACCENT_DARK, 30), 
                         (100 + i * 50, 200 + offset), 40 + i * 10)
            pg.draw.circle(screen, (*ACCENT_DARK, 30), 
                         (WINDOW_WIDTH - 100 - i * 50, 600 + offset), 40 + i * 10)
        
        title_font = pg.font.SysFont("Arial", 72, bold=True)
        subtitle_font = pg.font.SysFont("Arial", 28)
        
        draw_text_with_shadow(screen, "VIKINGS CHESS", title_font, (280, 100), ACCENT_COLOR, 4)
        draw_text_with_shadow(screen, "Strategic Board Game", subtitle_font, (420, 180), TEXT_SECONDARY)
        
        btn_font = pg.font.SysFont("Arial", 26, bold=True)
        
        pvp_btn = Enhanced_button(MAIN_MENU_TOP_BUTTON_x, MAIN_MENU_TOP_BUTTON_y, 
                                "⚔  Player vs Player  ⚔", screen, btn_font, 350, 75)
        pvai_btn = Enhanced_button(MAIN_MENU_TOP_BUTTON_x, MAIN_MENU_TOP_BUTTON_y + 95, 
                                  "🤖  Player vs AI  🤖", screen, btn_font, 350, 75)
        aivai_btn = Enhanced_button(MAIN_MENU_TOP_BUTTON_x, MAIN_MENU_TOP_BUTTON_y + 190,
                                   "🔥  AI vs AI  🔥", screen, btn_font, 350, 75)
        exit_btn = Enhanced_button(MAIN_MENU_TOP_BUTTON_x, MAIN_MENU_TOP_BUTTON_y + 285,
                                  "Exit", screen, btn_font, 350, 65)

        if pvp_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            pg.time.wait(100)
            game_window(screen, mode=0)

        if pvai_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            pg.time.wait(100)
            difficulty = difficulty_selection_screen(screen, mode=1)
            if difficulty:
                game_window(screen, mode=1, difficulty_p1=difficulty)

        if aivai_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            pg.time.wait(100)
            difficulties = difficulty_selection_screen(screen, mode=2)
            if difficulties:
                game_window(screen, mode=2, difficulty_p1=difficulties[0], 
                          difficulty_p2=difficulties[1])

        if exit_btn.draw_button(mouse_clicked):
            play_sound(click_snd)
            game_on = False
            pg.quit()
            return
        
        pg.display.update()

if __name__ == "__main__":
    print("\n" + "="*60)
    print(" VIKINGS CHESS - Playable Edition")
    print(" Optimized AI (Depths: 1,2,3,3,4) - Fast & Fun!")
    print("="*60)
    main()

# game_state.py

# global containers shared across the game
All_pieces = []
Attacker_pieces = []
Defender_pieces = []
selected_piece = None
show_valid_list = []
king_loc = []


def reset_state():
    global All_pieces, Attacker_pieces, Defender_pieces
    global selected_piece, show_valid_list, king_loc

    All_pieces = []
    Attacker_pieces = []
    Defender_pieces = []
    selected_piece = None
    show_valid_list = []
    king_loc = []

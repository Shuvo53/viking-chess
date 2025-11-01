# ai_engine.py

import random

from game_state import (
    All_pieces,
    Attacker_pieces,
    Defender_pieces,
)



class AIManager:
    def __init__(self, manager, screen, difficulty=3):
        self.manager = manager
        self.screen = screen
        self.difficulty = difficulty
        self.search_depth = self._depth_from_difficulty()
        self.nodes_searched = 0

    def _depth_from_difficulty(self):
        depth_map = {
            1: 1,
            2: 2,
            3: 3,
            4: 3,
            5: 4,
        }
        return depth_map.get(self.difficulty, 2)

    def move(self):
        self.nodes_searched = 0

        if self.difficulty <= 2:
            best_move = self._greedy_move()
        else:
            best_move = self._minimax_move()

        if best_move:
            piece, nr, nc = best_move
            self.manager.move_piece(piece, nr, nc, animated=True)

    # ---------- simple greedy ----------
    def _greedy_move(self):
        best_score = float("-inf")
        best_move = None

        pieces = Attacker_pieces[:] if not self.manager.turn else Defender_pieces[:]

        for piece in pieces:
            valid = self.manager.find_valid_moves(piece)
            for (r, c) in valid:
                score = self._score_greedy(piece, r, c)
                if score > best_score:
                    best_score = score
                    best_move = (piece, r, c)
        return best_move

    def _score_greedy(self, piece, row, col):
        score = 0

        # king wants corner
        if piece.piece_type == "k":
            corners = [
                (0, 0),
                (0, self.manager.board.columns - 1),
                (self.manager.board.rows - 1, 0),
                (self.manager.board.rows - 1, self.manager.board.columns - 1),
            ]
            min_dist = min(abs(row - cr) + abs(col - cc) for cr, cc in corners)
            score += (20 - min_dist) * 10

        elif piece.piece_type == "a":
            # get king
            king_row, king_col = self._find_king()
            dist = abs(row - king_row) + abs(col - king_col)
            score += (20 - dist) * 5
        else:
            # defenders protect king
            king_row, king_col = self._find_king()
            dist = abs(row - king_row) + abs(col - king_col)
            if dist <= 2:
                score += 50

        randomness = max(0, (6 - self.difficulty) * 10)
        score += random.randint(-randomness, randomness)
        return score

    # ---------- minimax ----------
    def _minimax_move(self):
        best_score = float("-inf")
        best_move = None
        alpha = float("-inf")
        beta = float("inf")

        pieces = Attacker_pieces[:] if not self.manager.turn else Defender_pieces[:]

        for piece in pieces:
            valid = self.manager.find_valid_moves(piece)
            for (r, c) in valid:
                old_r, old_c = piece.row, piece.col
                piece.row, piece.col = r, c

                score = self._minimax(self.search_depth - 1, alpha, beta, False, not self.manager.turn)

                piece.row, piece.col = old_r, old_c

                if score > best_score:
                    best_score = score
                    best_move = (piece, r, c)

                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break
        return best_move

    def _minimax(self, depth, alpha, beta, maximizing, is_attacker_turn):
        self.nodes_searched += 1
        if self.nodes_searched > 10000:
            return self._eval()

        if depth == 0 or self.manager.finish:
            return self._eval()

        pieces = Attacker_pieces[:] if is_attacker_turn else Defender_pieces[:]
        if depth <= 1 and len(pieces) > 6:
            pieces = pieces[:6]

        if maximizing:
            best = float("-inf")
            for piece in pieces:
                for (r, c) in self.manager.find_valid_moves(piece):
                    old_r, old_c = piece.row, piece.col
                    piece.row, piece.col = r, c

                    val = self._minimax(depth - 1, alpha, beta, False, not is_attacker_turn)

                    piece.row, piece.col = old_r, old_c

                    best = max(best, val)
                    alpha = max(alpha, val)
                    if beta <= alpha:
                        break
            return best
        else:
            best = float("inf")
            for piece in pieces:
                for (r, c) in self.manager.find_valid_moves(piece):
                    old_r, old_c = piece.row, piece.col
                    piece.row, piece.col = r, c

                    val = self._minimax(depth - 1, alpha, beta, True, not is_attacker_turn)

                    piece.row, piece.col = old_r, old_c

                    best = min(best, val)
                    beta = min(beta, val)
                    if beta <= alpha:
                        break
            return best

    def _find_king(self):
        for p in All_pieces:
            if p.piece_type == "k":
                return p.row, p.col
        return 0, 0

    def _eval(self):
        # piece count
        attackers = len(Attacker_pieces)
        defenders = len([p for p in Defender_pieces if p.piece_type != "k"])
        score = (attackers - defenders) * 50

        # king
        king = None
        for p in All_pieces:
            if p.piece_type == "k":
                king = p
                break

        if not king:
            # if king is gone, attackers win
            return 10000

        corners = [
            (0, 0),
            (0, self.manager.board.columns - 1),
            (self.manager.board.rows - 1, 0),
            (self.manager.board.rows - 1, self.manager.board.columns - 1),
        ]
        min_dist = min(abs(king.row - cr) + abs(king.col - cc) for cr, cc in corners)
        score -= min_dist * 30

        # attackers close to king = bad for defenders
        total_att_dist = 0
        for a in Attacker_pieces:
            total_att_dist += abs(a.row - king.row) + abs(a.col - king.col)
        if Attacker_pieces:
            avg = total_att_dist / len(Attacker_pieces)
            score += (20 - avg) * 20

        defenders_near_king = 0
        for d in Defender_pieces:
            if d.piece_type == "k":
                continue
            if abs(d.row - king.row) + abs(d.col - king.col) <= 2:
                defenders_near_king += 1
        score -= defenders_near_king * 25

        # small randomness
        randomness = max(0, (6 - self.difficulty) * 5)
        score += random.randint(-randomness, randomness)

        # flip depending on side to move
        if self.manager.turn:  # defender to move
            return -score
        return score

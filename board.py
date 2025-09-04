# board.py
from constants import *
from piece import Piece

class Board:
    def __init__(self):
        self.board = []
        self._create_board()

    def _create_board(self):
        initial_layout = [
            ['br', 'bn', 'bb', 'bq', 'bk', 'bb', 'bn', 'br'],
            ['bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['--', '--', '--', '--', '--', '--', '--', '--'],
            ['wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp'],
            ['wr', 'wn', 'wb', 'wq', 'wk', 'wb', 'wn', 'wr']
        ]
        for r, row_layout in enumerate(initial_layout):
            row_pieces = []
            for c, piece_id in enumerate(row_layout):
                if piece_id != '--':
                    color, ptype = piece_id[0], piece_id[1]
                    row_pieces.append(Piece(r, c, color, ptype))
                else:
                    row_pieces.append(None)
            self.board.append(row_pieces)

    def get_piece(self, row, col):
        return self.board[row][col]

    def make_move(self, start_pos, end_pos, promotion_choice='q'):
        s_r, s_c = start_pos
        e_r, e_c = end_pos
        piece = self.board[s_r][s_c]
        
        captured_piece = self.board[e_r][e_c]

        self.board[e_r][e_c] = piece
        self.board[s_r][s_c] = None
        if piece:
            piece.row, piece.col = e_r, e_c

        # Pawn Promotion
        if piece and piece.type == 'p' and (e_r == 0 or e_r == 7):
            self.board[e_r][e_c] = Piece(e_r, e_c, piece.color, promotion_choice)

        # En Passant capture
        if piece and piece.type == 'p' and e_c != s_c and captured_piece is None:
            self.board[s_r][e_c] = None

        # Castling move
        if piece and piece.type == 'k' and abs(s_c - e_c) == 2:
            if e_c > s_c: # Kingside
                rook = self.get_piece(e_r, 7)
                self.board[e_r][5] = rook
                self.board[e_r][7] = None
                if rook: rook.col = 5
            else: # Queenside
                rook = self.get_piece(e_r, 0)
                self.board[e_r][3] = rook
                self.board[e_r][0] = None
                if rook: rook.col = 3
        
        return captured_piece

    def get_all_valid_moves(self, color, last_move, has_moved):
        valid_moves = []
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.get_piece(r, c)
                if piece and piece.color == color:
                    moves = self.get_valid_moves_for_piece(piece, last_move, has_moved)
                    for move in moves:
                        valid_moves.append(((r,c), move))
        return valid_moves

    def get_valid_moves_for_piece(self, piece, last_move, has_moved):
        moves = self._get_pseudo_legal_moves(piece, last_move, has_moved)
        legal_moves = []
        for move in moves:
            if not self._move_leaves_king_in_check(piece, move):
                legal_moves.append(move)
        return legal_moves

    def _move_leaves_king_in_check(self, piece, move):
        import copy
        temp_board = copy.deepcopy(self)
        temp_board.make_move((piece.row, piece.col), move)
        return temp_board.is_in_check(piece.color)[0]

    def is_in_check(self, color):
        king_pos = self._find_king(color)
        if king_pos:
            opponent_color = 'w' if color == 'b' else 'b'
            if self._is_square_under_attack(king_pos[0], king_pos[1], opponent_color):
                 return True, king_pos
        return False, None

    def _find_king(self, color):
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.get_piece(r, c)
                if piece and piece.type == 'k' and piece.color == color:
                    return (r, c)
        return None

    def _is_square_under_attack(self, r, c, attacker_color):
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.get_piece(row, col)
                if piece and piece.color == attacker_color:
                    # Cek gerakan pseudo legal (tanpa cek skak)
                    if piece.type == 'k':
                        # Untuk Raja, kita hanya butuh gerakan dasarnya, bukan Rokade
                        pseudo_moves = []
                        king_moves = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
                        for dr, dc in king_moves:
                            nr, nc = row + dr, col + dc
                            if 0 <= nr < 8 and 0 <= nc < 8:
                                pseudo_moves.append((nr, nc))
                    else:
                        # Untuk pion lain, panggil seperti biasa
                        pseudo_moves = self._get_pseudo_legal_moves(piece, None, {})

                    if (r, c) in pseudo_moves:
                        return True
        return False
    
    def _get_pseudo_legal_moves(self, piece, last_move, has_moved):
        moves = []
        r, c, color, ptype = piece.row, piece.col, piece.color, piece.type

        if ptype == 'p':
            direction = -1 if color == 'w' else 1
            start_row = 6 if color == 'w' else 1
            if 0 <= r + direction < 8 and self.get_piece(r + direction, c) is None:
                moves.append((r + direction, c))
                if r == start_row and self.get_piece(r + 2 * direction, c) is None:
                    moves.append((r + 2 * direction, c))
            for dc in [-1, 1]:
                if 0 <= r + direction < 8 and 0 <= c + dc < 8:
                    target = self.get_piece(r + direction, c + dc)
                    if target and target.color != color:
                        moves.append((r + direction, c + dc))
            if last_move:
                (s_r, s_c), (e_r, e_c), p_moved_id = last_move
                if p_moved_id[1] == 'p' and abs(s_r - e_r) == 2 and r == e_r and abs(c - e_c) == 1:
                    moves.append((r + direction, e_c))

        elif ptype in 'rbq':
            directions = []
            if ptype in 'rq': directions.extend([(-1,0),(1,0),(0,-1),(0,1)])
            if ptype in 'bq': directions.extend([(-1,-1),(-1,1),(1,-1),(1,1)])
            for dr, dc in directions:
                for i in range(1, 8):
                    nr, nc = r + i * dr, c + i * dc
                    if 0 <= nr < 8 and 0 <= nc < 8:
                        target = self.get_piece(nr, nc)
                        if target is None: moves.append((nr, nc))
                        elif target.color != color:
                            moves.append((nr, nc))
                            break
                        else: break
                    else: break

        elif ptype == 'n':
            knight_moves = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
            for dr, dc in knight_moves:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    target = self.get_piece(nr, nc)
                    if target is None or target.color != color:
                        moves.append((nr, nc))

        elif ptype == 'k':
            king_moves = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
            for dr, dc in king_moves:
                nr, nc = r + dr, c + dc
                if 0 <= nr < 8 and 0 <= nc < 8:
                    target = self.get_piece(nr, nc)
                    if target is None or target.color != color:
                        moves.append((nr, nc))
            
            # Castling (hanya untuk pseudo legal, cek aman dilakukan nanti)
            in_check = self.is_in_check(color)[0]
            if has_moved:
                if not in_check and not has_moved.get(color+'k', True):
                    if not has_moved.get(color+'r_h', True) and self.get_piece(r,c+1) is None and self.get_piece(r,c+2) is None:
                        moves.append((r, c+2))
                    if not has_moved.get(color+'r_a', True) and self.get_piece(r,c-1) is None and self.get_piece(r,c-2) is None and self.get_piece(r,c-3) is None:
                        moves.append((r, c-3))
        return moves
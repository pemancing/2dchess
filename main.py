import pygame
from collections import Counter
import random
import sys

# --- KONSTANTA & SETUP ---
WIDTH, HEIGHT = 1200, 800 # Lebar ditambah 400px untuk panel samping
BOARD_WIDTH = 800
PANEL_WIDTH = 400
ROWS, COLS = 8, 8
SQUARE_SIZE = BOARD_WIDTH // COLS

# Warna (RGB)
BOARD_LIGHT = (238, 238, 210)
BOARD_DARK = (118, 150, 86)
PANEL_BG = (40, 40, 40)
HIGHLIGHT_COLOR = (186, 202, 68)
CHECK_HIGHLIGHT_COLOR = (255, 0, 0, 150)

# --- SETUP PYGAME ---
pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catur dengan AI Minimax")
FONT = pygame.font.SysFont("calibri", 50, True)
SMALL_FONT = pygame.font.SysFont("calibri", 24, True)

# --- REPRESENTASI PAPAN AWAL & PIECE VALUES ---
initial_board_state = [
    ['br', 'bn', 'bb', 'bq', 'bk', 'bb', 'bn', 'br'],
    ['bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp', 'bp'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['--', '--', '--', '--', '--', '--', '--', '--'],
    ['wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp', 'wp'],
    ['wr', 'wn', 'wb', 'wq', 'wk', 'wb', 'wn', 'wr']
]
piece_scores = {'k': 0, 'q': 9, 'r': 5, 'b': 3, 'n': 3, 'p': 1}

# --- MEMUAT GAMBAR PION ---
PIECE_IMAGES = {}

def load_images():
    pieces = ['wp', 'wr', 'wn', 'wb', 'wq', 'wk', 'bp', 'br', 'bn', 'bb', 'bq', 'bk']
    for piece in pieces:
        PIECE_IMAGES[piece] = pygame.transform.scale(
            pygame.image.load(f"assets/{piece}.png"), (SQUARE_SIZE, SQUARE_SIZE)
        )

# --- FUNGSI MENGGAMBAR ---
def show_menu():
    """
    Menampilkan menu utama dan menunggu pilihan pemain.
    Mengembalikan 'vs_ai' atau 'vs_player'.
    """
    run_menu = True
    title_font = pygame.font.SysFont("calibri", 70, True)
    button_font = pygame.font.SysFont("calibri", 50, True)

    vs_ai_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 - 100, 400, 80)
    vs_player_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 + 20, 400, 80)

    while run_menu:
        WIN.fill((20, 20, 20))
        title_text = title_font.render("CATUR MINIMAX", 1, (255, 255, 255))
        WIN.blit(title_text, (WIDTH / 2 - title_text.get_width() / 2, 150))
        
        pygame.draw.rect(WIN, (80, 80, 80), vs_ai_button)
        ai_text = button_font.render("Player vs AI", 1, (255, 255, 255))
        WIN.blit(ai_text, (vs_ai_button.x + (vs_ai_button.width - ai_text.get_width()) / 2, 
                           vs_ai_button.y + (vs_ai_button.height - ai_text.get_height()) / 2))
        
        pygame.draw.rect(WIN, (80, 80, 80), vs_player_button)
        player_text = button_font.render("Player vs Player", 1, (255, 255, 255))
        WIN.blit(player_text, (vs_player_button.x + (vs_player_button.width - player_text.get_width()) / 2, 
                               vs_player_button.y + (vs_player_button.height - player_text.get_height()) / 2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos
                if vs_ai_button.collidepoint(mouse_pos):
                    return 'vs_ai'
                if vs_player_button.collidepoint(mouse_pos):
                    return 'vs_player'
        
        pygame.display.update()

def draw_game_state(board, valid_moves, selected_pos, king_in_check_pos, captured_by_white, captured_by_black, game_mode):
    draw_board()
    if king_in_check_pos:
        draw_check_highlight(king_in_check_pos)
    if selected_pos:
        highlight_moves(valid_moves, selected_pos)
    draw_pieces(board)
    draw_captured_panel(captured_by_white, captured_by_black, game_mode)

def draw_board():
    for r in range(ROWS):
        for c in range(COLS):
            color = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
            pygame.draw.rect(WIN, color, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def draw_pieces(board):
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '--':
                WIN.blit(PIECE_IMAGES[piece], (c * SQUARE_SIZE, r * SQUARE_SIZE))

def highlight_moves(moves, selected_pos):
    if selected_pos:
        r, c = selected_pos
        pygame.draw.rect(WIN, HIGHLIGHT_COLOR, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
    for move in moves:
        r, c = move
        pygame.draw.circle(WIN, HIGHLIGHT_COLOR, (c * SQUARE_SIZE + SQUARE_SIZE // 2, r * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

def draw_check_highlight(pos):
    r, c = pos
    s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    s.fill(CHECK_HIGHLIGHT_COLOR)
    WIN.blit(s, (c * SQUARE_SIZE, r * SQUARE_SIZE))

def draw_game_over_text(text):
    text_obj = FONT.render(text, 1, (200, 20, 20))
    text_rect = text_obj.get_rect(center=(BOARD_WIDTH / 2, HEIGHT / 2))
    pygame.draw.rect(WIN, (255, 255, 255), text_rect.inflate(20, 20))
    WIN.blit(text_obj, text_rect)

def draw_captured_panel(captured_by_white, captured_by_black, game_mode):
    pygame.draw.rect(WIN, PANEL_BG, (BOARD_WIDTH, 0, PANEL_WIDTH, HEIGHT))
    
    white_title_text = "Captured by White (Player 1)"
    black_title_text = "Captured by Black " + ("(AI)" if game_mode == 'vs_ai' else "(Player 2)")

    white_title = SMALL_FONT.render(white_title_text, 1, (255, 255, 255))
    WIN.blit(white_title, (BOARD_WIDTH + 20, 20))
    for i, piece in enumerate(captured_by_white):
        img = pygame.transform.scale(PIECE_IMAGES[piece], (50, 50))
        x = BOARD_WIDTH + 20 + (i % 5) * 60
        y = 60 + (i // 5) * 60
        WIN.blit(img, (x, y))

    black_title = SMALL_FONT.render(black_title_text, 1, (255, 255, 255))
    WIN.blit(black_title, (BOARD_WIDTH + 20, HEIGHT // 2))
    for i, piece in enumerate(captured_by_black):
        img = pygame.transform.scale(PIECE_IMAGES[piece], (50, 50))
        x = BOARD_WIDTH + 20 + (i % 5) * 60
        y = HEIGHT // 2 + 40 + (i // 5) * 60
        WIN.blit(img, (x, y))

# --- FUNGSI LOGIKA HELPER & ATURAN ---
def get_pawn_moves(board, color, r, c, last_move):
    moves = []
    direction = -1 if color == 'w' else 1
    start_row = 6 if color == 'w' else 1
    if 0 <= r + direction < 8 and board[r + direction][c] == '--':
        moves.append((r + direction, c))
        if r == start_row and board[r + 2 * direction][c] == '--':
            moves.append((r + 2 * direction, c))
    for dc in [-1, 1]:
        if 0 <= r + direction < 8 and 0 <= c + dc < 8:
            target = board[r + direction][c + dc]
            if target != '--' and target[0] != color:
                moves.append((r + direction, c + dc))
    if last_move:
        (s_r, s_c), (e_r, e_c), piece_moved = last_move
        if piece_moved[1] == 'p' and abs(s_r - e_r) == 2 and r == e_r and abs(c - e_c) == 1:
            moves.append((r + direction, e_c))
    return moves

def get_sliding_moves(board, color, r, c, directions):
    moves = []
    for dr, dc in directions:
        for i in range(1, 8):
            nr, nc = r + i * dr, c + i * dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                target = board[nr][nc]
                if target == '--': moves.append((nr, nc))
                elif target[0] != color:
                    moves.append((nr, nc))
                    break
                else: break
            else: break
    return moves

def get_knight_moves(board, color, r, c):
    moves, knight_moves = [], [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
    for dr, dc in knight_moves:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and (board[nr][nc] == '--' or board[nr][nc][0] != color):
            moves.append((nr, nc))
    return moves

def get_king_moves(board, color, r, c, has_moved, in_check):
    moves, king_moves = [], [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    for dr, dc in king_moves:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and (board[nr][nc] == '--' or board[nr][nc][0] != color):
            moves.append((nr, nc))
    if has_moved:
        king_id = color + 'k'
        if not in_check and not has_moved.get(king_id, True):
            if not has_moved.get(color+'r_h', True) and board[r][c+1] == '--' and board[r][c+2] == '--':
                if not is_square_under_attack(board, r, c+1, color) and not is_square_under_attack(board, r, c+2, color):
                    moves.append((r, c+2))
            if not has_moved.get(color+'r_a', True) and board[r][c-1] == '--' and board[r][c-2] == '--' and board[r][c-3] == '--':
                if not is_square_under_attack(board, r, c-1, color) and not is_square_under_attack(board, r, c-2, color):
                    moves.append((r, c-3))
    return moves

def get_valid_moves_for_piece(board, piece, r, c, last_move, has_moved):
    moves, ptype, color = [], piece[1], piece[0]
    in_check, _ = is_in_check(board, color)
    if ptype == 'p': moves = get_pawn_moves(board, color, r, c, last_move)
    elif ptype == 'r': moves = get_sliding_moves(board, color, r, c, [(-1,0),(1,0),(0,-1),(0,1)])
    elif ptype == 'b': moves = get_sliding_moves(board, color, r, c, [(-1,-1),(-1,1),(1,-1),(1,1)])
    elif ptype == 'q': moves = get_sliding_moves(board, color, r, c, [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)])
    elif ptype == 'n': moves = get_knight_moves(board, color, r, c)
    elif ptype == 'k': moves = get_king_moves(board, color, r, c, has_moved, in_check)
    legal_moves = []
    for move in moves:
        temp_board = [row[:] for row in board]
        make_move(temp_board, (r, c), move, 'q')
        if not is_in_check(temp_board, color)[0]:
            legal_moves.append(move)
    return legal_moves

def get_all_valid_moves(board, color, last_move, has_moved):
    valid_moves = []
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '--' and piece[0] == color:
                moves = get_valid_moves_for_piece(board, piece, r, c, last_move, has_moved)
                for move in moves:
                    valid_moves.append(((r,c), move))
    return valid_moves

def find_king(board, color):
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == color + 'k': return (r, c)
    return None

def is_square_under_attack(board, r, c, attacker_color):
    for row in range(ROWS):
        for col in range(COLS):
            piece = board[row][col]
            if piece != '--' and piece[0] == attacker_color:
                ptype = piece[1]
                if ptype == 'p':
                    direction = -1 if attacker_color == 'w' else 1
                    for dc in [-1, 1]:
                        if row + direction == r and col + dc == c: return True
                elif ptype == 'n':
                    if (r, c) in get_knight_moves(board, attacker_color, row, col): return True
                elif ptype == 'k':
                    if (r, c) in get_king_moves(board, attacker_color, row, col, {}, False): return True
                else:
                    directions = []
                    if ptype in 'rq': directions.extend([(-1,0),(1,0),(0,-1),(0,1)])
                    if ptype in 'bq': directions.extend([(-1,-1),(-1,1),(1,-1),(1,1)])
                    for dr, dc in directions:
                        for i in range(1, 8):
                            nr, nc = row + i * dr, col + i * dc
                            if nr == r and nc == c: return True
                            if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] != '--': break
    return False

def is_in_check(board, color):
    king_pos = find_king(board, color)
    if king_pos:
        opponent_color = 'w' if color == 'b' else 'b'
        if is_square_under_attack(board, king_pos[0], king_pos[1], opponent_color):
             return True, king_pos
    return False, None

def check_game_status(board, turn, last_move, has_moved, fifty_move_counter, position_history):
    valid_moves = get_all_valid_moves(board, turn, last_move, has_moved)
    in_check, _ = is_in_check(board, turn)
    if not valid_moves and in_check: return "Skakmat! " + ("Putih" if turn == 'b' else "Hitam") + " Menang."
    if not valid_moves and not in_check: return "Patek! Game Seri."
    if fifty_move_counter >= 100: return "Seri! Aturan 50 Langkah."
    board_tuple = tuple(map(tuple, board))
    if position_history.get(board_tuple, 0) >= 3: return "Seri! Repetisi Tiga Kali."
    if check_insufficient_material(board): return "Seri! Materi Tidak Cukup."
    return None

def check_insufficient_material(board):
    pieces = [p for row in board for p in row if p != '--']
    if len(pieces) == 2: return True
    if len(pieces) == 3 and any(p[1] in 'bn' for p in pieces): return True
    return False

def make_move(board, start_pos, end_pos, promotion_choice):
    s_r, s_c = start_pos
    e_r, e_c = end_pos
    piece = board[s_r][s_c]
    board[e_r][e_c] = piece
    board[s_r][s_c] = '--'
    if piece[1] == 'p' and (e_r == 0 or e_r == 7):
        board[e_r][e_c] = piece[0] + promotion_choice
    if piece[1] == 'p' and e_c != s_c and board[e_r][e_c] == '--':
        board[s_r][e_c] = '--'
    if piece[1] == 'k' and abs(s_c - e_c) == 2:
        if e_c > s_c:
            rook = board[e_r][7]
            board[e_r][5] = rook
            board[e_r][7] = '--'
        else:
            rook = board[e_r][0]
            board[e_r][3] = rook
            board[e_r][0] = '--'

def handle_pawn_promotion(turn):
    options = ['q', 'r', 'b', 'n']
    y_pos = HEIGHT // 2 - SQUARE_SIZE // 2
    draw_game_over_text("Pilih Promosi Pion:")
    for i, p_char in enumerate(options):
        piece_id = turn + p_char
        x_pos = BOARD_WIDTH // 2 - (2 * SQUARE_SIZE) + i * SQUARE_SIZE
        WIN.blit(PIECE_IMAGES[piece_id], (x_pos, y_pos))
    pygame.display.update()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                if y_pos <= y <= y_pos + SQUARE_SIZE:
                    for i, p_char in enumerate(options):
                        x_start = BOARD_WIDTH // 2 - (2 * SQUARE_SIZE) + i * SQUARE_SIZE
                        if x_start <= x <= x_start + SQUARE_SIZE: return p_char
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

# --- AI LOGIC (MINIMAX) ---
def evaluate_board(board):
    score = 0
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != '--':
                score += piece_scores[piece[1]] if piece[0] == 'w' else -piece_scores[piece[1]]
    return score

def minimax(board, depth, alpha, beta, is_maximizing, last_move, has_moved):
    if depth == 0:
        return evaluate_board(board)
    
    turn = 'w' if is_maximizing else 'b'
    moves = get_all_valid_moves(board, turn, last_move, has_moved)
    
    if not moves:
        if is_in_check(board, turn)[0]:
            return -float('inf') if is_maximizing else float('inf')
        return 0

    if is_maximizing:
        max_eval = -float('inf')
        for move in moves:
            start_pos, end_pos = move
            piece_moved = board[start_pos[0]][start_pos[1]]
            temp_board = [row[:] for row in board]
            make_move(temp_board, start_pos, end_pos, 'q')
            next_last_move = (start_pos, end_pos, piece_moved)
            evaluation = minimax(temp_board, depth - 1, alpha, beta, False, next_last_move, has_moved)
            max_eval = max(max_eval, evaluation)
            alpha = max(alpha, evaluation)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = float('inf')
        for move in moves:
            start_pos, end_pos = move
            piece_moved = board[start_pos[0]][start_pos[1]]
            temp_board = [row[:] for row in board]
            make_move(temp_board, start_pos, end_pos, 'q')
            next_last_move = (start_pos, end_pos, piece_moved)
            evaluation = minimax(temp_board, depth - 1, alpha, beta, True, next_last_move, has_moved)
            min_eval = min(min_eval, evaluation)
            beta = min(beta, evaluation)
            if beta <= alpha:
                break
        return min_eval

def find_best_move(board, last_move, has_moved):
    best_move, best_value = None, float('inf')
    thinking_text = FONT.render("AI is thinking...", 1, (255, 255, 0))
    text_rect = thinking_text.get_rect(center=(BOARD_WIDTH/2, HEIGHT/2))
    WIN.blit(thinking_text, text_rect)
    pygame.display.update()

    valid_moves = get_all_valid_moves(board, 'b', last_move, has_moved)
    random.shuffle(valid_moves)

    for move in valid_moves:
        start_pos, end_pos = move
        piece_moved = board[start_pos[0]][start_pos[1]]
        temp_board = [row[:] for row in board]
        make_move(temp_board, start_pos, end_pos, 'q')
        simulated_last_move = (start_pos, end_pos, piece_moved)
        move_value = minimax(temp_board, 2, -float('inf'), float('inf'), True, simulated_last_move, has_moved)
        if move_value < best_value:
            best_value = move_value
            best_move = move
    return best_move

# --- FUNGSI UTAMA (GAME LOOP) ---
def main():
    load_images()
    game_mode = show_menu()
    run = True
    clock = pygame.time.Clock()
    board = [row[:] for row in initial_board_state]
    selected_piece_pos, valid_moves, turn, game_over_message = None, [], 'w', None
    has_moved = {'wk':False,'bk':False,'wr_a':False,'wr_h':False,'br_a':False,'br_h':False}
    last_move, fifty_move_counter = None, 0
    position_history = Counter({tuple(map(tuple, board)): 1})
    captured_by_white, captured_by_black = [], []

    while run:
        king_in_check, king_in_check_pos = is_in_check(board, turn)

        # --- GILIRAN AI ---
        if game_mode == 'vs_ai' and turn == 'b' and not game_over_message:
            ai_move = find_best_move(board, last_move, has_moved)
            if ai_move:
                start_pos, end_pos = ai_move
                piece = board[start_pos[0]][start_pos[1]]
                captured_piece = board[end_pos[0]][end_pos[1]]
                if captured_piece != '--': captured_by_black.append(captured_piece)
                is_pawn_move = piece[1] == 'p'
                if captured_piece != '--' or is_pawn_move: fifty_move_counter = 0
                else: fifty_move_counter += 1
                make_move(board, start_pos, end_pos, 'q')
                if piece[1] in 'kr': has_moved[piece + ('_a' if start_pos[1]==0 else '_h' if start_pos[1]==7 else '')] = True
                last_move = (start_pos, end_pos, piece)
                position_history[tuple(map(tuple, board))] += 1
                turn = 'w'
                game_over_message = check_game_status(board, turn, last_move, has_moved, fifty_move_counter, position_history)
        
        # --- EVENT HANDLING (PLAYER) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN and (game_mode == 'vs_player' or turn == 'w') and not game_over_message:
                y, x = pygame.mouse.get_pos()
                if x > BOARD_WIDTH: continue
                r, c = x // SQUARE_SIZE, y // SQUARE_SIZE
                
                if selected_piece_pos:
                    if (r, c) in valid_moves:
                        start_pos, end_pos = selected_piece_pos, (r, c)
                        piece = board[start_pos[0]][start_pos[1]]
                        
                        captured_piece = board[end_pos[0]][end_pos[1]]
                        # Cek siapa yang makan
                        if turn == 'w':
                            if captured_piece != '--': captured_by_white.append(captured_piece)
                        else: # Giliran 'b'
                            if captured_piece != '--': captured_by_black.append(captured_piece)

                        is_pawn_move = piece[1] == 'p'
                        if captured_piece != '--' or is_pawn_move: fifty_move_counter = 0
                        else: fifty_move_counter += 1
                        
                        promotion_choice = 'q'
                        if piece[1] == 'p' and (end_pos[0] == 0 or end_pos[0] == 7):
                           promotion_choice = handle_pawn_promotion(turn)
                        
                        make_move(board, start_pos, end_pos, promotion_choice)
                        if piece[1] in 'kr': has_moved[piece + ('_a' if start_pos[1]==0 else '_h' if start_pos[1]==7 else '')] = True
                        last_move = (start_pos, end_pos, piece)
                        position_history[tuple(map(tuple, board))] += 1
                        
                        turn = 'b' if turn == 'w' else 'w' # Ganti giliran
                        
                        game_over_message = check_game_status(board, turn, last_move, has_moved, fifty_move_counter, position_history)
                    
                    selected_piece_pos, valid_moves = None, []
                else: # Jika belum ada pion yang dipilih
                    piece = board[r][c]
                    if piece != '--' and piece[0] == turn:
                        selected_piece_pos = (r, c)
                        valid_moves = get_valid_moves_for_piece(board, piece, r, c, last_move, has_moved)

        # --- MENGGAMBAR TAMPILAN ---
        draw_game_state(board, valid_moves, selected_piece_pos, king_in_check_pos if king_in_check else None, captured_by_white, captured_by_black, game_mode)
        if game_over_message:
            draw_game_over_text(game_over_message)
        pygame.display.update()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
# game.py (Versi Final yang Sudah Diperbaiki dan Ditingkatkan)

import pygame
import sys
import random
from collections import Counter
from constants import *
from board import Board
from piece import Piece
import time # Import modul time

class Game:
    def __init__(self):
        pygame.init()
        self.win = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Catur Minimax")
        
        self.font = pygame.font.SysFont("calibri", 50, True)
        self.small_font = pygame.font.SysFont("calibri", 24, True)
        self.title_font = pygame.font.SysFont("calibri", 70, True)
        
        self.game_state = 'menu'
        self.game_mode = None
        self.white_score = 0
        self.black_score = 0
        
        # Inisialisasi awal untuk timer
        self.white_time = 600
        self.black_time = 600
        self.turn_start_time = time.time()

        # --- FIX BARU: Inisialisasi daftar bidak yang ditangkap ---
        self.captured_by_white = []
        self.captured_by_black = []
        
        self.rematch_button = pygame.Rect(WIDTH / 2 - 250, HEIGHT / 2 + 50, 200, 60)
        self.exit_button = pygame.Rect(WIDTH / 2 + 50, HEIGHT / 2 + 50, 200, 60)
        
        self.piece_images = {}
        self._load_images()
        
        self.menu_board = Board() 
        
        self.blur_alpha = 150 
        self.blur_transition_speed = 5
        

    def _load_images(self):
        pieces = ['wp', 'wr', 'wn', 'wb', 'wq', 'wk', 'bp', 'br', 'bn', 'bb', 'bq', 'bk']
        for piece in pieces:
            image = pygame.image.load(f"assets/{piece}.png")
            scaled_image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
            if piece.startswith('b'):
                scaled_image = pygame.transform.rotate(scaled_image, 180)
            self.piece_images[piece] = scaled_image

    def reset_game(self, reset_scores=False):
        self.board = Board()
        self.turn = 'w'
        self.selected_piece_pos = None
        self.valid_moves = []
        self.game_over_message = None
        self.has_moved = {'wk':False,'bk':False,'wr_a':False,'wr_h':False,'br_a':False,'br_h':False}
        self.last_move = None
        self.fifty_move_counter = 0
        self.position_history = Counter({self._board_to_tuple(): 1})
        self.captured_by_white = []
        self.captured_by_black = []
        self.game_state = 'playing'
        
        self.white_time = 600
        self.black_time = 600
        self.turn_start_time = time.time()
        
        self.blur_alpha = 150 # Reset blur ke awal saat game dimulai

        if reset_scores:
            self.white_score = 0
            self.black_score = 0
            
    # game.py

    # game.py

    def run(self):
        run = True
        clock = pygame.time.Clock()
        while run:
            clock.tick(60)

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    run = False

            if self.game_state == 'menu':
                mode = self.handle_menu_events(events) 
                if mode:
                    self.game_mode = mode
                    self.game_state = 'transition_to_game'

            elif self.game_state == 'transition_to_game':
                self.blur_alpha = max(0, self.blur_alpha - self.blur_transition_speed)
                if self.blur_alpha == 0:
                    self.reset_game(reset_scores=True)
                    
            elif self.game_state == 'playing':
                # --- FIX: PANGGIL FUNGSI TIMER DI SINI ---
                self.update_timers()
                
                if self.game_mode == 'vs_ai' and self.turn == 'b' and not self.game_over_message:
                    self.handle_ai_turn()
                for event in events:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_mouse_click(event.pos)
            
            elif self.game_state == 'game_over':
                for event in events:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.rematch_button.collidepoint(event.pos):
                            self.reset_game()
                        elif self.exit_button.collidepoint(event.pos):
                            run = False
            
            self.draw()
            pygame.display.update()

        pygame.quit()
        sys.exit()

    def update_timers(self):
        if self.game_over_message: return
        
        # Hitung waktu yang telah berlalu sejak frame terakhir
        current_time = time.time()
        elapsed_time = current_time - self.turn_start_time

        if self.turn == 'w':
            self.white_time -= elapsed_time
            if self.white_time <= 0:
                self.white_time = 0
                self.game_over_message = "Waktu Habis! Hitam Menang."
                self.black_score += 1
                self.game_state = 'game_over'
        else:
            self.black_time -= elapsed_time
            if self.black_time <= 0:
                self.black_time = 0
                self.game_over_message = "Waktu Habis! Putih Menang."
                self.white_score += 1
                self.game_state = 'game_over'
        
        # Update 'turn_start_time' ke waktu sekarang untuk acuan frame berikutnya
        self.turn_start_time = current_time

    def handle_mouse_click(self, pos):
        if self.game_over_message: return
        if self.game_mode == 'vs_ai' and self.turn == 'b': return

        x, y = pos 
        if x > BOARD_WIDTH: return
        
        r = y // SQUARE_SIZE 
        c = x // SQUARE_SIZE 
        
        if self.selected_piece_pos:
            if (r, c) in self.valid_moves:
                self.execute_move(self.selected_piece_pos, (r, c))
            
            self.selected_piece_pos = None
            self.valid_moves = []
        else:
            piece = self.board.get_piece(r, c)
            if piece and piece.color == self.turn:
                self.selected_piece_pos = (r, c)
                self.valid_moves = self.board.get_valid_moves_for_piece(piece, self.last_move, self.has_moved)

    # game.py

    def handle_ai_turn(self):
        # --- FIX: Hitung waktu berpikir AI ---
        start_think_time = time.time()

        ai_move = self.find_best_move()

        end_think_time = time.time()
        thinking_duration = end_think_time - start_think_time
        
        # Kurangi waktu AI dengan durasi berpikirnya
        self.black_time -= thinking_duration

        if ai_move:
            self.execute_move(ai_move[0], ai_move[1])

    def execute_move(self, start_pos, end_pos):
        piece = self.board.get_piece(start_pos[0], start_pos[1])
        
        captured_piece = self.board.get_piece(end_pos[0], end_pos[1])
        if self.turn == 'w':
            if captured_piece: self.captured_by_white.append(captured_piece)
        else:
            if captured_piece: self.captured_by_black.append(captured_piece)

        is_pawn_move = piece and piece.type == 'p'
        if captured_piece or is_pawn_move: self.fifty_move_counter = 0
        else: self.fifty_move_counter += 1

        promotion_choice = 'q'
        if piece and piece.type == 'p' and (end_pos[0] == 0 or end_pos[0] == 7):
           promotion_choice = self.handle_pawn_promotion()

        self.board.make_move(start_pos, end_pos, promotion_choice)

        if piece and piece.type in 'kr':
            key = piece.id + ('_a' if start_pos[1]==0 else '_h' if start_pos[1]==7 else '')
            self.has_moved[key] = True

        self.last_move = (start_pos, end_pos, piece.id if piece else None)
        self.position_history[self._board_to_tuple()] += 1
        
        self.change_turn()
        
        self.game_over_message = self.check_game_status()
        if self.game_over_message:
            self.game_state = 'game_over'
            if "Putih Menang" in self.game_over_message:
                self.white_score += 1
            elif "Hitam Menang" in self.game_over_message:
                self.black_score += 1

    def change_turn(self):
        self.turn = 'b' if self.turn == 'w' else 'w'
        self.turn_start_time = time.time()

    # game.py

    def draw(self):
        # Jika state-nya menu, gambar background DAN tombol-tombolnya
        if self.game_state == 'menu':
            self._draw_board_and_pieces(self.menu_board)
            self._draw_captured_panel()
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, self.blur_alpha))
            self.win.blit(s, (0, 0))

            # Gambar Teks dan Tombol (dipindahkan ke sini)
            vs_ai_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 - 100, 400, 80)
            vs_player_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 + 20, 400, 80)
            title_text = self.title_font.render("CATUR MINIMAX", 1, (255, 255, 255))
            self.win.blit(title_text, (WIDTH / 2 - title_text.get_width() / 2, 150))
            pygame.draw.rect(self.win, (80, 80, 80), vs_ai_button)
            ai_text = self.font.render("Player vs AI", 1, (255, 255, 255))
            self.win.blit(ai_text, (vs_ai_button.x + (vs_ai_button.width - ai_text.get_width()) / 2, vs_ai_button.y + (vs_ai_button.height - ai_text.get_height()) / 2))
            pygame.draw.rect(self.win, (80, 80, 80), vs_player_button)
            player_text = self.font.render("Player vs Player", 1, (255, 255, 255))
            self.win.blit(player_text, (vs_player_button.x + (vs_player_button.width - player_text.get_width()) / 2, vs_player_button.y + (vs_player_button.height - player_text.get_height()) / 2))
            return

        # Jika state-nya transisi, gambar background yang blurnya memudar
        if self.game_state == 'transition_to_game':
            self._draw_board_and_pieces(self.menu_board)
            self._draw_captured_panel()
            if self.blur_alpha > 0:
                s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                s.fill((0, 0, 0, self.blur_alpha))
                self.win.blit(s, (0, 0))
            return

        # Jika state-nya playing atau game_over, gambar papan game utama
        king_in_check, king_pos = self.board.is_in_check(self.turn)
        self._draw_board_and_pieces(self.board)
        if king_in_check:
            self._draw_check_highlight(king_pos)
        if self.selected_piece_pos:
            self._highlight_moves()
        self._draw_captured_panel()
        
        if self.game_state == 'game_over':
            self._draw_game_over_menu()


    def evaluate_board(self, board_obj):
        score = 0
        for r in range(ROWS):
            for c in range(COLS):
                piece = board_obj.get_piece(r, c)
                if piece:
                    score += PIECE_SCORES[piece.type] if piece.color == 'w' else -PIECE_SCORES[piece.type]
        return score

    def minimax(self, board_obj, depth, alpha, beta, is_maximizing, last_move, has_moved):
        if depth == 0:
            return self.evaluate_board(board_obj)
        
        turn = 'w' if is_maximizing else 'b'
        moves = board_obj.get_all_valid_moves(turn, last_move, has_moved)
        
        if not moves:
            if board_obj.is_in_check(turn)[0]:
                return -float('inf') if is_maximizing else float('inf')
            return 0

        if is_maximizing:
            max_eval = -float('inf')
            for move in moves:
                start_pos, end_pos = move
                piece_moved = board_obj.get_piece(start_pos[0], start_pos[1])
                import copy
                temp_board = copy.deepcopy(board_obj)
                temp_board.make_move(start_pos, end_pos)
                next_last_move = (start_pos, end_pos, piece_moved.id)
                evaluation = self.minimax(temp_board, depth - 1, alpha, beta, False, next_last_move, has_moved)
                max_eval = max(max_eval, evaluation)
                alpha = max(alpha, evaluation)
                if beta <= alpha: break
            return max_eval
        else:
            min_eval = float('inf')
            for move in moves:
                start_pos, end_pos = move
                piece_moved = board_obj.get_piece(start_pos[0], start_pos[1])
                import copy
                temp_board = copy.deepcopy(board_obj)
                temp_board.make_move(start_pos, end_pos)
                next_last_move = (start_pos, end_pos, piece_moved.id)
                evaluation = self.minimax(temp_board, depth - 1, alpha, beta, True, next_last_move, has_moved)
                min_eval = min(min_eval, evaluation)
                beta = min(beta, evaluation)
                if beta <= alpha: break
            return min_eval

    def find_best_move(self):
        best_move, best_value = None, float('inf')
        thinking_text = self.font.render("AI is thinking...", 1, (255, 255, 0))
        text_rect = thinking_text.get_rect(center=(BOARD_WIDTH/2, HEIGHT/2))
        self.win.blit(thinking_text, text_rect)
        pygame.display.update()

        valid_moves = self.board.get_all_valid_moves('b', self.last_move, self.has_moved)
        random.shuffle(valid_moves)

        for move in valid_moves:
            import copy
            temp_board = copy.deepcopy(self.board)
            start_pos, end_pos = move
            piece_moved = temp_board.get_piece(start_pos[0], start_pos[1])
            temp_board.make_move(start_pos, end_pos)
            simulated_last_move = (start_pos, end_pos, piece_moved.id)
            move_value = self.minimax(temp_board, 2, -float('inf'), float('inf'), True, simulated_last_move, self.has_moved)
            if move_value < best_value:
                best_value = move_value
                best_move = move
        return best_move

    def check_game_status(self):
        valid_moves = self.board.get_all_valid_moves(self.turn, self.last_move, self.has_moved)
        in_check, _ = self.board.is_in_check(self.turn)
        if not valid_moves and in_check: return "Skakmat! " + ("Putih" if self.turn == 'b' else "Hitam") + " Menang."
        if not valid_moves and not in_check: return "Patek! Game Seri."
        if self.fifty_move_counter >= 100: return "Seri! Aturan 50 Langkah."
        if self.position_history[self._board_to_tuple()] >= 3: return "Seri! Repetisi Tiga Kali."
        
        pieces = [p for row in self.board.board for p in row if p]
        if len(pieces) == 2: return "Seri! Materi Tidak Cukup."
        if len(pieces) == 3 and any(p.type in 'bn' for p in pieces): return "Seri! Materi Tidak Cukup."
        
        return None

    def _board_to_tuple(self):
        return tuple(map(lambda row: tuple(p.id if p else '--' for p in row), self.board.board))
    
    # Menerima argumen board_obj agar bisa menggambar menu_board atau board utama
    def _draw_board_and_pieces(self, board_to_draw): 
        for r in range(ROWS):
            for c in range(COLS):
                color = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
                pygame.draw.rect(self.win, color, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        
        for r in range(ROWS):
            for c in range(COLS):
                piece = board_to_draw.get_piece(r, c) # Menggunakan board_to_draw
                if piece:
                    self.win.blit(self.piece_images[piece.id], (c * SQUARE_SIZE, r * SQUARE_SIZE))
    
    def _draw_check_highlight(self, pos):
        r, c = pos
        s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        s.fill(CHECK_HIGHLIGHT_COLOR)
        self.win.blit(s, (c * SQUARE_SIZE, r * SQUARE_SIZE))

    def _highlight_moves(self):
        r, c = self.selected_piece_pos
        pygame.draw.rect(self.win, HIGHLIGHT_COLOR, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        for move in self.valid_moves:
            r_m, c_m = move
            pygame.draw.circle(self.win, HIGHLIGHT_COLOR, (c_m * SQUARE_SIZE + SQUARE_SIZE // 2, r_m * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

    def _draw_captured_panel(self):
        pygame.draw.rect(self.win, PANEL_BG, (BOARD_WIDTH, 0, PANEL_WIDTH, HEIGHT))
        
        score_text = f"Score: {self.white_score} - {self.black_score}"
        score_surface = self.font.render(score_text, 1, (255, 255, 255))
        self.win.blit(score_surface, (BOARD_WIDTH + PANEL_WIDTH/2 - score_surface.get_width()/2, 20))

        white_minutes, white_seconds = divmod(self.white_time, 60)
        white_timer_text = f"{int(white_minutes):02}:{int(white_seconds):02}"
        white_timer_surface = self.font.render(white_timer_text, 1, (255, 255, 255))
        self.win.blit(white_timer_surface, (BOARD_WIDTH + PANEL_WIDTH/2 - white_timer_surface.get_width()/2, HEIGHT - 80))
        
        white_title_text = "Captured by White (Player 1)"
        white_title = self.small_font.render(white_title_text, 1, (255, 255, 255))
        self.win.blit(white_title, (BOARD_WIDTH + 20, HEIGHT - 120))
        for i, piece in enumerate(self.captured_by_white):
            img = pygame.transform.scale(self.piece_images[piece.id], (40, 40))
            x = BOARD_WIDTH + 20 + (i % 8) * 45
            y = HEIGHT - 180 + (i // 8) * 45
            self.win.blit(img, (x, y))

        black_minutes, black_seconds = divmod(self.black_time, 60)
        black_timer_text = f"{int(black_minutes):02}:{int(black_seconds):02}"
        black_timer_surface = self.font.render(black_timer_text, 1, (255, 255, 255))
        self.win.blit(black_timer_surface, (BOARD_WIDTH + PANEL_WIDTH/2 - black_timer_surface.get_width()/2, 90))

        black_title_text = "Captured by Black " + ("(AI)" if self.game_mode == 'vs_ai' else "(Player 2)")
        black_title = self.small_font.render(black_title_text, 1, (255, 255, 255))
        self.win.blit(black_title, (BOARD_WIDTH + 20, 150))
        for i, piece in enumerate(self.captured_by_black):
            img = pygame.transform.scale(self.piece_images[piece.id], (40, 40))
            x = BOARD_WIDTH + 20 + (i % 8) * 45
            y = 190 + (i // 8) * 45
            self.win.blit(img, (x, y))
    
    def _draw_game_over_menu(self):
        s = pygame.Surface((BOARD_WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((0, 0, 0, 150))
        self.win.blit(s, (0, 0))

        text_obj = self.font.render(self.game_over_message, 1, (220, 20, 20))
        text_rect = text_obj.get_rect(center=(BOARD_WIDTH / 2, HEIGHT / 2 - 50))
        self.win.blit(text_obj, text_rect)
        
        pygame.draw.rect(self.win, (80, 180, 80), self.rematch_button)
        rematch_text = self.font.render("Rematch", 1, (255, 255, 255))
        self.win.blit(rematch_text, (self.rematch_button.x + (self.rematch_button.width - rematch_text.get_width()) / 2, self.rematch_button.y + 5))
        
        pygame.draw.rect(self.win, (180, 80, 80), self.exit_button)
        exit_text = self.font.render("Exit", 1, (255, 255, 255))
        self.win.blit(exit_text, (self.exit_button.x + (self.exit_button.width - exit_text.get_width()) / 2, self.exit_button.y + 5))
    
    def handle_pawn_promotion(self):
        options = ['q', 'r', 'b', 'n']
        y_pos = HEIGHT // 2 - SQUARE_SIZE // 2
        
        s = pygame.Surface((BOARD_WIDTH, SQUARE_SIZE + 60), pygame.SRCALPHA)
        s.fill((50, 50, 50, 220))
        self.win.blit(s, (0, y_pos - 30))
        
        promo_text = self.font.render("Pilih Promosi Pion:", 1, (255,255,255))
        self.win.blit(promo_text, (BOARD_WIDTH/2 - promo_text.get_width()/2, y_pos - 25))

        for i, p_char in enumerate(options):
            piece_id = self.turn + p_char
            x_pos = BOARD_WIDTH // 2 - (2 * SQUARE_SIZE) + i * SQUARE_SIZE
            self.win.blit(self.piece_images[piece_id], (x_pos, y_pos + 30))
        pygame.display.update()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = event.pos
                    if y_pos + 30 <= y <= y_pos + 30 + SQUARE_SIZE:
                        for i, p_char in enumerate(options):
                            x_start = BOARD_WIDTH // 2 - (2 * SQUARE_SIZE) + i * SQUARE_SIZE
                            if x_start <= x <= x_start + SQUARE_SIZE: return p_char
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

    def handle_menu_events(self, events):
        vs_ai_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 - 100, 400, 80)
        vs_player_button = pygame.Rect(WIDTH / 2 - 200, HEIGHT / 2 + 20, 400, 80)
        
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if vs_ai_button.collidepoint(event.pos): 
                    return 'vs_ai'
                if vs_player_button.collidepoint(event.pos): 
                    return 'vs_player'
        
        return None
"""Pygame interface: menu, board drawing and mouse controls."""
import math
import threading

import pygame

import ai
from game import Game, SIZE

# ---- layout
CELL, GAP, MARGIN = 54, 12, 24
BOARD = SIZE * CELL + (SIZE - 1) * GAP
PANEL_X = MARGIN * 2 + BOARD
WIDTH, HEIGHT = PANEL_X + 250, BOARD + MARGIN * 2

# ---- players: player 0 (Blue, bottom) moves first; in Human vs Computer the computer is Red
NAMES = ['Blue', 'Red']
HUMAN, COMPUTER = 0, 1

# ---- colours
BACKGROUND = (34, 36, 48)
BOARD_COLOR = (88, 62, 44)
CELL_COLOR = (222, 196, 160)
MOVE_COLOR = (150, 210, 140)
WALL_COLOR = (245, 175, 60)
GOOD_PREVIEW, BAD_PREVIEW = (110, 200, 110), (210, 80, 80)
PAWN_COLORS = [(60, 120, 225), (220, 70, 70)]
TEXT_COLOR = (235, 235, 240)

ALL_WALLS = [(o, r, c) for o in 'HV' for r in range(SIZE - 1) for c in range(SIZE - 1)]


# ---------------------------------------------------------------- geometry
def cell_rect(cell):
    return pygame.Rect(MARGIN + cell[1] * (CELL + GAP), MARGIN + cell[0] * (CELL + GAP), CELL, CELL)


def wall_rect(wall):
    orientation, r, c = wall
    x, y = MARGIN + c * (CELL + GAP), MARGIN + r * (CELL + GAP)
    if orientation == 'H':
        return pygame.Rect(x, y + CELL, 2 * CELL + GAP, GAP)
    return pygame.Rect(x + CELL, y, GAP, 2 * CELL + GAP)


def cell_at(pos):
    """The square under the mouse, or None (the gaps between squares are not squares)."""
    col, dx = divmod(pos[0] - MARGIN, CELL + GAP)
    row, dy = divmod(pos[1] - MARGIN, CELL + GAP)
    if 0 <= row < SIZE and 0 <= col < SIZE and dx < CELL and dy < CELL:
        return (row, col)
    return None


def wall_at(pos):
    """The wall whose slot is under the mouse, or None."""
    hits = [w for w in ALL_WALLS if wall_rect(w).collidepoint(pos)]
    if not hits:
        return None
    return min(hits, key=lambda w: math.dist(wall_rect(w).center, pos))


class Button:
    def __init__(self, rect, label, action):
        self.rect, self.label, self.action = pygame.Rect(rect), label, action

    def draw(self, screen, font):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(screen, (90, 100, 140) if hover else (62, 70, 105), self.rect, border_radius=8)
        label = font.render(self.label, True, TEXT_COLOR)
        screen.blit(label, label.get_rect(center=self.rect.center))


# ---------------------------------------------------------------- application
class App:
    def __init__(self):
        pygame.display.init()    # display and fonts only, no audio needed
        pygame.font.init()
        pygame.display.set_caption('Quoridor')
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.font = pygame.font.SysFont(None, 26)
        self.small = pygame.font.SysFont(None, 22)
        self.big = pygame.font.SysFont(None, 56)

        self.state = 'menu'          # 'menu' or 'game'
        self.game = Game()
        self.ai_name = None          # None = Human vs Human, else 'Easy' / 'Medium' / 'Hard'
        self.job = None              # the computer's move while it is thinking
        self.message = ''

        modes = [('Human vs Human', None), ('Computer: Easy', 'Easy'),
                 ('Computer: Medium', 'Medium'), ('Computer: Hard', 'Hard')]
        self.menu_buttons = [
            Button((WIDTH // 2 - 130, 200 + 70 * i, 260, 50), label, lambda m=mode: self.start(m))
            for i, (label, mode) in enumerate(modes)]
        x = PANEL_X + 10
        self.game_buttons = [Button((x, HEIGHT - 190, 220, 44), 'Undo (U)', self.undo),
                             Button((x, HEIGHT - 135, 220, 44), 'Reset (R)', self.reset),
                             Button((x, HEIGHT - 80, 220, 44), 'Menu (Esc)', self.open_menu)]

    # ------------------------------------------------------------ actions
    def start(self, ai_name):
        self.ai_name = ai_name
        self.reset()
        self.state = 'game'

    def reset(self):
        self.game = Game()
        self.job = None              # a computer still thinking is ignored
        self.message = ''

    def open_menu(self):
        self.job = None
        self.state = 'menu'

    def undo(self):
        """Take back the last move (in Human vs Computer: back to the human's turn)."""
        if self.job is not None:
            return
        if self.game.history:
            self.game.undo()
        if self.ai_name and self.game.turn != HUMAN and self.game.history:
            self.game.undo()
        self.message = ''

    def human_can_play(self):
        return (self.state == 'game' and self.game.winner is None and self.job is None
                and (self.ai_name is None or self.game.turn == HUMAN))

    def on_click(self, pos):
        buttons = self.menu_buttons if self.state == 'menu' else self.game_buttons
        for button in buttons:
            if button.rect.collidepoint(pos):
                button.action()
                return
        if not self.human_can_play():
            return
        cell = cell_at(pos)
        if cell:
            if cell in self.game.pawn_moves(self.game.turn):
                self.game.do(('move',) + cell)
                self.message = ''
            else:
                self.message = 'Invalid move'
            return
        wall = wall_at(pos)
        if wall:
            problem = self.game.wall_problem(wall)
            if problem:
                self.message = problem
            else:
                self.game.do(('wall',) + wall)
                self.message = ''

    def update_ai(self):
        """Run the computer's turn in a thread so the window stays responsive."""
        if self.state != 'game' or self.ai_name is None or self.game.winner is not None:
            return
        if self.job is None and self.game.turn == COMPUTER:
            job = {'move': None}
            self.job = job
            choose = ai.AI_LEVELS[self.ai_name]
            snapshot = self.game.copy()
            threading.Thread(target=lambda: job.update(move=choose(snapshot)), daemon=True).start()
        elif self.job is not None and self.job['move'] is not None:
            move, self.job = self.job['move'], None
            self.game.do(move)

    # ------------------------------------------------------------ drawing
    def text(self, string, font, pos, color=TEXT_COLOR):
        self.screen.blit(font.render(string, True, color), pos)

    def draw_menu(self):
        title = self.big.render('QUORIDOR', True, WALL_COLOR)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 120)))
        for button in self.menu_buttons:
            button.draw(self.screen, self.font)
        hint = self.small.render('Click a green square to move. Click a gap between squares to place a wall.',
                                 True, TEXT_COLOR)
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 60)))

    def draw_board(self):
        pygame.draw.rect(self.screen, BOARD_COLOR,
                         (MARGIN - 8, MARGIN - 8, BOARD + 16, BOARD + 16), border_radius=8)
        moves = self.game.pawn_moves(self.game.turn) if self.human_can_play() else []
        for r in range(SIZE):
            for c in range(SIZE):
                pygame.draw.rect(self.screen, MOVE_COLOR if (r, c) in moves else CELL_COLOR,
                                 cell_rect((r, c)), border_radius=6)
        for wall in self.game.walls:
            pygame.draw.rect(self.screen, WALL_COLOR, wall_rect(wall), border_radius=4)

        if self.human_can_play() and cell_at(pygame.mouse.get_pos()) is None:   # wall preview
            wall = wall_at(pygame.mouse.get_pos())
            if wall:
                ok = self.game.wall_problem(wall) is None
                pygame.draw.rect(self.screen, GOOD_PREVIEW if ok else BAD_PREVIEW,
                                 wall_rect(wall), border_radius=4)

        for player, cell in enumerate(self.game.pawns):
            center = cell_rect(cell).center
            if player == self.game.turn and self.game.winner is None:
                pygame.draw.circle(self.screen, (255, 255, 255), center, CELL // 2 - 2)
            pygame.draw.circle(self.screen, PAWN_COLORS[player], center, CELL // 2 - 6)

    def player_label(self, player):
        if self.ai_name and player == COMPUTER:
            return f'Computer ({NAMES[player]})'
        return f'Player {player + 1} ({NAMES[player]})'

    def draw_panel(self):
        g, x = self.game, PANEL_X + 10
        mode = 'Human vs Human' if self.ai_name is None else f'Human vs Computer ({self.ai_name})'
        self.text(mode, self.small, (x, MARGIN))

        if g.winner is not None:
            self.text(f'{self.player_label(g.winner)} wins!', self.font, (x, 80), PAWN_COLORS[g.winner])
        elif self.job is not None:
            self.text('Computer is thinking...', self.font, (x, 80), PAWN_COLORS[g.turn])
        else:
            self.text(f"{self.player_label(g.turn)}'s turn", self.font, (x, 80), PAWN_COLORS[g.turn])

        for player in range(2):
            y = 140 + 40 * player
            pygame.draw.circle(self.screen, PAWN_COLORS[player], (x + 10, y + 10), 10)
            self.text(f'{NAMES[player]}: {g.walls_left[player]} walls left', self.font, (x + 30, y))

        self.text(self.message, self.font, (x, 260), (255, 130, 110))
        self.text('Green square: valid move', self.small, (x, 320))
        self.text('Gap between squares: wall', self.small, (x, 345))
        for button in self.game_buttons:
            button.draw(self.screen, self.font)

    def draw_winner_banner(self):
        label = self.big.render(f'{NAMES[self.game.winner]} wins!', True, (255, 255, 255))
        box = label.get_rect(center=(MARGIN + BOARD // 2, MARGIN + BOARD // 2)).inflate(60, 40)
        pygame.draw.rect(self.screen, (20, 20, 30), box, border_radius=12)
        pygame.draw.rect(self.screen, PAWN_COLORS[self.game.winner], box, 4, border_radius=12)
        self.screen.blit(label, label.get_rect(center=box.center))

    def draw(self):
        self.screen.fill(BACKGROUND)
        if self.state == 'menu':
            self.draw_menu()
        else:
            self.draw_board()
            self.draw_panel()
            if self.game.winner is not None:
                self.draw_winner_banner()
        pygame.display.flip()

    # ------------------------------------------------------------ main loop
    def run(self):
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.on_click(event.pos)
                if event.type == pygame.KEYDOWN and self.state == 'game':
                    if event.key == pygame.K_u:
                        self.undo()
                    elif event.key == pygame.K_r:
                        self.reset()
                    elif event.key == pygame.K_ESCAPE:
                        self.open_menu()
            self.update_ai()
            self.draw()
            clock.tick(30)


import random
import pygame
import time
import sys
import math

pygame.init()

cell_size = 28
top_bar = 40

DIFFICULTIES = {"bebe": (8, 8, 10),
                "facil": (12, 12, 25),
                "medio": (16, 16, 50),
                "dificil": (20, 20, 100)}

difficulty = "facil"
ROWS, COLS, MINES = DIFFICULTIES[difficulty]

WIDTH = COLS * cell_size
HEIGHT = ROWS * cell_size + top_bar

game_width = WIDTH
game_height = HEIGHT

GRAY = (200, 200, 200)
DARK = (120, 120, 120)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 200)
GREEN = (0, 200, 0)
YELLOW = (255, 220, 0)

font = pygame.font.SysFont(None, 26)

final_time = None
particles = []
explosion_particles = []
explosion_stars = []
pending_explosions = []
exploded_mines = set()

shake_x = 0
shake_y = 0
shake_vx = 0
shake_vy = 0

# ESTRELLAS
def draw_star(surface, x, y, size, color, spikes=5):
    points = []
    for i in range(spikes * 2):
        angle = i * math.pi / spikes
        r = size if i % 2 == 0 else size // 2
        px = x + math.cos(angle) * r
        py = y + math.sin(angle) * r
        points.append((px, py))
    pygame.draw.polygon(surface, color, points)

# JUEGO
def reset_game():
    global grid, revealed, flagged, mines
    global game_over, win, screen
    global first_click, start_time, final_time
    global particles, explosion_particles, explosion_stars, pending_explosions
    global shake_x, shake_y, shake_vx, shake_vy

    global WIDTH, HEIGHT
    WIDTH = COLS * cell_size
    HEIGHT = ROWS * cell_size + top_bar

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
    revealed = [[False for _ in range(COLS)] for _ in range(ROWS)]
    flagged = [[False for _ in range(COLS)] for _ in range(ROWS)]

    mines = set()

    game_over = False
    win = False
    first_click = True
    start_time = None
    final_time = None

    particles = []
    explosion_particles = []
    explosion_stars = []
    pending_explosions = []

# MINAS
def generate_mines(sr, sc):
    while len(mines) < MINES:
        r = random.randint(0, ROWS - 1)
        c = random.randint(0, COLS - 1)

        if abs(r - sr) <= 1 and abs(c - sc) <= 1:
            continue

        mines.add((r, c))

    for r, c in mines:
        grid[r][c] = -1

    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c] == -1:
                continue
            count = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if (r + dr, c + dc) in mines:
                        count += 1
            grid[r][c] = count

# LOGICA
def reveal(r, c):
    if r < 0 or r >= ROWS or c < 0 or c >= COLS:
        return
    if revealed[r][c] or flagged[r][c]:
        return

    revealed[r][c] = True

    if grid[r][c] == 0:
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr != 0 or dc != 0:
                    reveal(r + dr, c + dc)

def neighbors(r, c):
    if not revealed[r][c] or grid[r][c] <= 0:
        return False

    count_flags = sum(
        1
        for dr in [-1, 0, 1]
        for dc in [-1, 0, 1]
        if 0 <= r + dr < ROWS and 0 <= c + dc < COLS
        and flagged[r + dr][c + dc]
    )

    if count_flags != grid[r][c]:
        return False

    hit_mine = False

    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                if flagged[nr][nc]:
                    continue
                if grid[nr][nc] == -1:
                    hit_mine = True
                else:
                    reveal(nr, nc)

    return hit_mine

def handle_action(action, r, c):
    global game_over, first_click, start_time, final_time
    
    if game_over:
        return

    if action == "reveal":
        if first_click:
            generate_mines(r, c)
            first_click = False
            start_time = time.time()

        if flagged[r][c]:
            return

        if grid[r][c] == -1:
            game_over = True
            final_time = time.time() - start_time

        # EXPLOSIONES
            cx = c * cell_size + cell_size // 2
            cy = r * cell_size + top_bar + cell_size // 2

            for (mr, mc) in mines:
                mx = mc * cell_size + cell_size // 2
                my = mr * cell_size + top_bar + cell_size // 2

                dist = math.hypot(mx - cx, my - cy)

                pending_explosions.append({
                    "x": mx,
                    "y": my,
                    "r": mr,
                    "c": mc,
                    "delay": 0.05 + dist * 0.004
                })

            for mr, mc in mines:
                revealed[mr][mc] = True

        else:
            reveal(r, c)

    elif action == "flag":
        if not revealed[r][c]:
            flagged[r][c] = not flagged[r][c]

    elif action == "neighbors":
        if neighbors(r, c):
            game_over = True
            final_time = time.time() - start_time

# MENU DE AYUDA

def help_button_rect():
    return pygame.Rect(WIDTH - 30, 7, 22, 26)

def resize_window(show):
    """Agrandar la ventana para el menu y restaurarla al tablero al cerrarlo."""
    global screen

    if show:
        window_width = max(WIDTH, 350)
        window_height = max(HEIGHT, 290)
        screen = pygame.display.set_mode((window_width, window_height))
    else:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))

def draw_help():
    window_width, window_height = screen.get_size()

    overlay = pygame.Surface((window_width, window_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    # Ventana de ayuda: siempre tiene el mismo tamaño
    panel_w = 350
    panel_h = 290

    panel_x = (window_width - panel_w) // 2
    panel_y = (window_height - panel_h) // 2

    panel = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

    pygame.draw.rect(screen, GRAY, panel)
    pygame.draw.rect(screen, BLACK, panel, 3)

    # Titulo
    title_font = pygame.font.SysFont(None, 34)
    small_font = pygame.font.SysFont(None, 23)
    tiny_font = pygame.font.SysFont(None, 18)

    title = title_font.render("HOW TO PLAY", True, BLACK)
    screen.blit(title, (panel_x + 12, panel_y + 12))

    pygame.draw.line(screen, DARK, (panel_x + 10, panel_y + 42),
                    (panel_x + panel_w - 10, panel_y + 42), 2)

    # Controles
    controls = [("LMB", "Reveal tile"), ("RMB", "Place / remove flag"),
                ("Click #", "Open neighbors"), ("1 - 4", "Change difficulty"),
                ("R", "Restart game"), ("H", "Show / hide help"),]

    y = panel_y + 55

    for key, action in controls:
        key_text = small_font.render(key, True, BLUE)
        action_text = small_font.render(action, True, BLACK)

        screen.blit(key_text, (panel_x + 12, y))
        screen.blit(action_text, (panel_x + 82, y))

        y += 23

    # Aclaracion
    info1 = tiny_font.render("* Clicking a number opens its neighbors", True, BLACK)
    info2 = tiny_font.render("when the correct number of flags is placed.", True, BLACK)

    screen.blit(info1, (panel_x + 12, y + 2))
    screen.blit(info2, (panel_x + 12, y + 17))

    # Boton GOT IT
    button_w = min(110, panel_w - 24)
    button_h = 30

    button = pygame.Rect(panel_x + (panel_w - button_w) // 2,
                         panel_y + panel_h - 42, button_w, button_h)

    pygame.draw.rect(screen, DARK, button)
    pygame.draw.rect(screen, BLACK, button, 2)

    button_font = pygame.font.SysFont(None, 25)
    button_text = button_font.render("GOT IT", True, WHITE)

    screen.blit(button_text, button_text.get_rect(center=button.center))

def draw():
    screen.fill(BLACK)

# TIEMPO
    if final_time is not None:
        timer = int(final_time)
    elif start_time:
        timer = int(time.time() - start_time)
    else:
        timer = 0

    remaining = MINES - sum(sum(row) for row in flagged)

    pygame.draw.rect(screen, DARK, (0, 0, WIDTH, top_bar))
    screen.blit(font.render(f"Mines: {remaining}", True, WHITE), (10, 10))
    screen.blit(font.render(f"Time: {timer}", True, WHITE), (WIDTH - 100, 10))
    # Boton de ayuda
    help_rect = help_button_rect()

    pygame.draw.rect(screen, GRAY, help_rect)
    pygame.draw.rect(screen, BLACK, help_rect, 2)

    help_text = font.render("?", True, BLACK)
    screen.blit(help_text, help_text.get_rect(center=help_rect.center))
        
# GRILLA
    for r in range(ROWS):
        for c in range(COLS):
            x = c * cell_size
            y = r * cell_size + top_bar
            rect = pygame.Rect(x, y, cell_size, cell_size)

            if revealed[r][c]:
                pygame.draw.rect(screen, WHITE, rect)
                if grid[r][c] > 0:
                    screen.blit(font.render(str(grid[r][c]), True, BLUE), (x + 8, y + 4))
                if grid[r][c] == -1:
                    if (r, c) in exploded_mines:
                        pygame.draw.circle(screen, RED, (x + 14, y + 14), 7)
                    else:
                        pygame.draw.circle(screen, BLACK, (x + 14, y + 14), 7)
            else:
                pygame.draw.rect(screen, GRAY, rect)
                if flagged[r][c]:
                    pygame.draw.circle(screen, BLACK, (x + 14, y + 14), 5)

            pygame.draw.rect(screen, DARK, rect, 1)

# EXPLOSIONES
    dt = 1/90
    for e in pending_explosions[:]:
        e["delay"] -= dt
        if e["delay"] <= 0:
            cx, cy = e["x"], e["y"]
            revealed[e["r"]][e["c"]] = True
            exploded_mines.add((e["r"], e["c"]))
            
            for _ in range(70):
                explosion_particles.append({
                    "x": cx,
                    "y": cy,
                    "vx": random.uniform(-7, 7),
                    "vy": random.uniform(-7, 7),
                    "life": random.randint(50, 100)
                })

            for _ in range(12):
                explosion_stars.append({
                    "x": cx,
                    "y": cy,
                    "vx": random.uniform(-6, 6),
                    "vy": random.uniform(-6, 6),
                    "life": random.randint(60, 120),
                    "color": random.choice([
                        (255, 220, 0),
                        (255, 150, 0),
                        (255, 80, 0)
                    ])
                })

            pending_explosions.remove(e)

# ANIMACION GANAR
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.05
        p["life"] -= 1

        draw_star(screen, int(p["x"]), int(p["y"]), 4, (255,255,100), 5)

        if p["life"] <= 0:
            particles.remove(p)

# ANIMACION PERDER
    for p in explosion_particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vy"] += 0.2
        p["life"] -= 1

        pygame.draw.circle(screen, (255, 200, 0), (int(p["x"]), int(p["y"])), 3)

        if p["life"] <= 0:
            explosion_particles.remove(p)
            
    for s in explosion_stars[:]:
        s["x"] += s["vx"]
        s["y"] += s["vy"]
        s["vy"] += 0.15
        s["life"] -= 1

        draw_star(screen, int(s["x"]), int(s["y"]), 6, s["color"], spikes=6)

        if s["life"] <= 0:
            explosion_stars.remove(s)

# TEXTO
    if game_over:
        msg = "YOU WIN!" if win else "GAME OVER"
    
        t = pygame.time.get_ticks() / 300
    
        base_size = 60
        while True:
            f = pygame.font.SysFont(None, base_size)
            if f.render(msg, True, (0,0,0)).get_width() <= WIDTH * 0.7:
                break
            base_size -= 2
    
        if win:
            scale = 1 + 0.06 * math.sin(t * 2)
            offset_x = int(2 * math.sin(t * 2))
            offset_y = int(3 * math.sin(t * 1.5))
        else:
            scale = 1
            offset_x = int(6 * math.sin(t * 15))
            offset_y = int(2 * math.sin(t * 20))
    
        size = int(base_size * scale)
        f = pygame.font.SysFont(None, size)
    
        center = (WIDTH//2 + offset_x, HEIGHT//2 + offset_y)
    
        if win:
            main_color = GREEN
            pulse = int(40 * (1 + math.sin(t * 2)))
            glow_color = (160 + pulse, 255, 0)
        else:
            main_color = RED
            glow_color = (255, 140, 50)
    
        for dx in range(-3,4):
            for dy in range(-3,4):
                if dx == 0 and dy == 0:
                    continue
                surf = f.render(msg, True, glow_color)
                rect = surf.get_rect(center=(center[0]+dx, center[1]+dy))
                screen.blit(surf, rect)
    
        for dx,dy in [(-2,0),(2,0),(0,-2),(0,2)]:
            surf = f.render(msg, True, (0,0,0))
            rect = surf.get_rect(center=(center[0]+dx, center[1]+dy))
            screen.blit(surf, rect)
    
        surf = f.render(msg, True, main_color)
        rect = surf.get_rect(center=center)
        screen.blit(surf, rect)

    # MOSTRAR MENU DE AYUDA
    if show_help:
        draw_help()

show_help = True

reset_game()
resize_window(True)
pygame.display.set_caption("Minesweeper 🚩")

while True:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:
                reset_game()
                if show_help:
                    resize_window(True)

            elif event.key == pygame.K_1:
                difficulty = "bebe"
            elif event.key == pygame.K_2:
                difficulty = "facil"
            elif event.key == pygame.K_3:
                difficulty = "medio"
            elif event.key == pygame.K_4:
                difficulty = "dificil"

            if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                ROWS, COLS, MINES = DIFFICULTIES[difficulty]
                reset_game()
                if show_help:
                    resize_window(True)

            if event.key == pygame.K_h:
                show_help = not show_help
                resize_window(show_help)
                continue

            if event.key == pygame.K_ESCAPE and show_help:
                show_help = False
                resize_window(False)
                continue

            if show_help:
                continue

        if event.type == pygame.MOUSEBUTTONDOWN:
            if show_help:
                if event.button == 1:
                    panel_w = 350
                    panel_h = 290

                    window_width, window_height = screen.get_size()
                    panel_x = (window_width - panel_w) // 2
                    panel_y = (window_height - panel_h) // 2

                    button_w = min(110, panel_w - 24)

                    close_button = pygame.Rect(
                        panel_x + (panel_w - button_w) // 2,
                        panel_y + panel_h - 42,
                        button_w,
                        30
                    )

                    if close_button.collidepoint(event.pos):
                        show_help = False
                        resize_window(False)

                continue
            x, y = pygame.mouse.get_pos()
            if y < top_bar:
                if help_button_rect().collidepoint((x, y)):
                    show_help = True
                    resize_window(True)
                continue

            r = (y - top_bar) // cell_size
            c = x // cell_size

            if event.button == 1:
                if not flagged[r][c]:
                    if revealed[r][c]:
                        handle_action("neighbors", r, c)
                    else:
                        handle_action("reveal", r, c)

            elif event.button == 3:
                handle_action("flag", r, c)

# WIN CHECK
    if not game_over:
        safe = ROWS * COLS - MINES
        revealed_count = sum(sum(row) for row in revealed)
        win = (revealed_count == safe)

        if win:
            game_over = True
            final_time = time.time() - start_time

            for _ in range(120):
                particles.append({
                    "x": random.randint(0, WIDTH),
                    "y": random.randint(0, HEIGHT),
                    "vx": random.uniform(-2, 2),
                    "vy": random.uniform(-5, -1),
                    "life": random.randint(60, 120)
                })

    draw()
    pygame.display.flip()
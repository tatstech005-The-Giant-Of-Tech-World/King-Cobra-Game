import pygame
import random
import math

pygame.init()

# =========================================================
# WINDOW
# =========================================================
WIDTH, HEIGHT = 900, 600
WINDOW_WIDTH, WINDOW_HEIGHT = 1250, 760
main_screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
GAME_X, GAME_Y = 20, 130
screen = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("KING COBRA - TITANOBOA EVOLUTION")
clock = pygame.time.Clock()

# =========================================================
# COLORS
# =========================================================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (210, 0, 20)
DARK_RED = (100, 0, 10)
BLUE = (0, 0, 255)
GRAY = (150, 150, 150)
PINK = (255, 100, 160)
ORANGE = (255, 140, 20)
YELLOW = (255, 220, 30)
PURPLE = (170, 70, 220)
GREEN = (0, 150, 50)
BROWN = (130, 75, 25)

font = pygame.font.SysFont("Arial", 22, bold=True)
small_font = pygame.font.SysFont("Arial", 17, bold=True)
big_font = pygame.font.SysFont("Arial", 55, bold=True)
ui_font = pygame.font.SysFont("Arial", 25, bold=True)
readme_font = pygame.font.SysFont("Arial", 16)

# =========================================================
# GAME SETTINGS
# =========================================================
COBRA_EATS = 5
ANACONDA_EATS = 10
SPEEDS = {1: 2.8, 2: 3.8, 3: 4.5}
BODY_WIDTHS = {1: 10, 2: 17, 3: 27}
RAT_TIMES = {1: 3000, 2: 2000}
GROWTH = 35
MAX_BODY_LENGTH = 1100

TITANOBOA_CHICKEN_LIFE = 1000       # chicken changes place every 1 second
EGG_LIFE = 500                      # egg remains for 0.5 second
USER_RAT_LIFE = 500                 # each user rat remains for 0.5 second
MAX_USER_MISSES = 7
RAGE_SCORE_TARGET = 1500
RAGE_WAIT_MS = 15000
RAGE_AI_SPEED = 0.2
RAGE_EAT_DURATION = 3000
RAGE_COLORS = [(255, 0, 0), (255, 130, 0), (255, 220, 0),
               (0, 190, 80), (0, 120, 255), (120, 40, 220), (255, 50, 170)]

# =========================================================
# GENERAL HELPERS
# =========================================================
def random_position(margin=65):
    return [
        random.randint(margin, WIDTH - margin),
        random.randint(margin + 45, HEIGHT - margin)
    ]


def safe_position(snakes, margin=65):
    for _ in range(500):
        p = random_position(margin)
        if all(
            math.dist(p, segment) > 45
            for snake in snakes
            for segment in snake
        ):
            return p
    return random_position(margin)


def make_snake(x, y, direction=(1, 0), count=55, spacing=2.8):
    dx, dy = direction
    return [
        [x - dx * i * spacing, y - dy * i * spacing]
        for i in range(count)
    ]


def move_snake(snake, direction, speed, length):
    hx, hy = snake[0]
    new_head = [hx + direction[0] * speed, hy + direction[1] * speed]
    snake.insert(0, new_head)
    max_points = max(20, int(length / max(speed, 0.1)) + 1)
    while len(snake) > max_points:
        snake.pop()
    return new_head


def inside_walls(head, margin=25):
    return (
        margin < head[0] < WIDTH - margin
        and margin < head[1] < HEIGHT - margin
    )


# =========================================================
# DRAWING: BODY AND SNAKES
# =========================================================
def draw_body(snake, color, width):
    points = [(int(p[0]), int(p[1])) for p in snake]
    if len(points) < 2:
        return
    pygame.draw.lines(screen, color, False, points, width)
    for x, y in points[1:-1]:
        pygame.draw.circle(screen, color, (x, y), max(2, width // 2))


def draw_tongue(hx, hy, dx, dy, px, py, thickness=2):
    if pygame.time.get_ticks() % 1800 < 350:
        sx, sy = hx + dx * 12, hy + dy * 12
        ex, ey = hx + dx * 25, hy + dy * 25
        pygame.draw.line(screen, RED, (int(sx), int(sy)),
                         (int(ex), int(ey)), thickness)
        for side in (-1, 1):
            pygame.draw.line(
                screen, RED, (int(ex), int(ey)),
                (int(ex + dx * 7 + px * side * 5),
                 int(ey + dy * 7 + py * side * 5)), thickness
            )


def draw_cobra(snake, direction, color=BLACK, label=None):
    hx, hy = snake[0]
    dx, dy = direction
    px, py = -dy, dx
    draw_body(snake, color, BODY_WIDTHS[1])

    hood = [
        (hx - dx * 4 + px * 9, hy - dy * 4 + py * 9),
        (hx - dx * 19 + px * 25, hy - dy * 19 + py * 25),
        (hx - dx * 39 + px * 19, hy - dy * 39 + py * 19),
        (hx - dx * 44, hy - dy * 44),
        (hx - dx * 39 - px * 19, hy - dy * 39 - py * 19),
        (hx - dx * 19 - px * 25, hy - dy * 19 - py * 25),
        (hx - dx * 4 - px * 9, hy - dy * 4 - py * 9)
    ]
    pygame.draw.polygon(screen, color, [(int(x), int(y)) for x, y in hood])
    pygame.draw.circle(screen, color, (int(hx), int(hy)), 8)
    for side in (-1, 1):
        pygame.draw.circle(
            screen, RED,
            (int(hx + dx * 4 + px * side * 5),
             int(hy + dy * 4 + py * side * 5)), 2
        )
    draw_tongue(hx, hy, dx, dy, px, py)


def draw_anaconda(snake, direction):
    hx, hy = snake[0]
    dx, dy = direction
    px, py = -dy, dx
    draw_body(snake, RED, BODY_WIDTHS[2])
    pygame.draw.circle(screen, DARK_RED, (int(hx), int(hy)), 16)
    pygame.draw.circle(screen, RED, (int(hx), int(hy)), 11)
    for side in (-1, 1):
        ex = hx + dx * 7 + px * side * 9
        ey = hy + dy * 7 + py * side * 9
        pygame.draw.circle(screen, YELLOW, (int(ex), int(ey)), 4)
        pygame.draw.circle(screen, BLACK, (int(ex), int(ey)), 2)
    draw_tongue(hx, hy, dx, dy, px, py, 3)


def draw_titanoboa(snake, direction):
    hx, hy = snake[0]
    dx, dy = direction
    px, py = -dy, dx
    draw_body(snake, BLUE, BODY_WIDTHS[3])
    pygame.draw.circle(screen, BLUE, (int(hx), int(hy)), 23)
    pygame.draw.ellipse(
        screen, BLUE,
        (int(hx + dx * 5 - 17), int(hy + dy * 5 - 17), 34, 34)
    )
    for side in (-1, 1):
        ex = hx + dx * 10 + px * side * 13
        ey = hy + dy * 10 + py * side * 13
        pygame.draw.circle(screen, RED, (int(ex), int(ey)), 5)
        pygame.draw.circle(screen, BLACK, (int(ex), int(ey)), 2)
    draw_tongue(hx, hy, dx, dy, px, py, 4)


# =========================================================
# FOOD DRAWING
# =========================================================
def draw_rat(x, y, large=False):
    x, y = int(x), int(y)
    if large:
        pygame.draw.lines(screen, BLACK, False,
                          [(x - 20, y + 5), (x - 38, y + 15),
                           (x - 45, y + 7)], 4)
        pygame.draw.ellipse(screen, BLACK, (x - 23, y - 13, 45, 27))
        pygame.draw.circle(screen, BLACK, (x + 21, y - 7), 14)
        pygame.draw.circle(screen, BLACK, (x + 13, y - 20), 8)
        pygame.draw.circle(screen, BLACK, (x + 27, y - 20), 8)
        pygame.draw.circle(screen, RED, (x + 27, y - 10), 4)
        pygame.draw.circle(screen, RED, (x + 34, y - 5), 4)
    else:
        pygame.draw.lines(screen, PINK, False,
                          [(x - 12, y + 2), (x - 24, y + 9),
                           (x - 31, y + 3)], 3)
        pygame.draw.ellipse(screen, PURPLE, (x - 17, y - 9, 31, 19))
        pygame.draw.ellipse(screen, BLUE, (x - 9, y - 8, 19, 16))
        pygame.draw.circle(screen, GRAY, (x + 13, y - 5), 9)
        pygame.draw.circle(screen, PINK, (x + 8, y - 14), 5)
        pygame.draw.circle(screen, ORANGE, (x + 17, y - 14), 5)
        pygame.draw.circle(screen, BLACK, (x + 16, y - 7), 2)
        pygame.draw.circle(screen, RED, (x + 22, y - 4), 3)


def draw_chicken(x, y):
    x, y = int(x), int(y)
    # Body, wing, head, beak, legs and tail
    pygame.draw.ellipse(screen, (250, 220, 80), (x - 23, y - 15, 45, 31))
    pygame.draw.ellipse(screen, WHITE, (x - 10, y - 10, 20, 17))
    pygame.draw.circle(screen, (250, 220, 80), (x + 18, y - 13), 13)
    pygame.draw.polygon(screen, ORANGE,
                        [(x + 28, y - 13), (x + 40, y - 8), (x + 28, y - 4)])
    pygame.draw.circle(screen, RED, (x + 14, y - 27), 5)
    pygame.draw.circle(screen, RED, (x + 21, y - 27), 5)
    pygame.draw.circle(screen, BLACK, (x + 22, y - 16), 2)
    pygame.draw.line(screen, ORANGE, (x - 7, y + 13), (x - 9, y + 23), 3)
    pygame.draw.line(screen, ORANGE, (x + 8, y + 13), (x + 9, y + 23), 3)


def draw_egg(x, y):
    x, y = int(x), int(y)
    pygame.draw.ellipse(screen, RED, (x - 9, y - 13, 18, 26))
    pygame.draw.ellipse(screen, DARK_RED, (x - 9, y - 13, 18, 26), 2)


# =========================================================
# ANGRY / RAINBOW COBRA DRAWING
# =========================================================
def draw_rage_cobra(snake, direction, head_radius):
    points = [(int(p[0]), int(p[1])) for p in snake]
    if len(points) > 1:
        for i in range(len(points) - 1):
            color = RAGE_COLORS[(i // 5) % len(RAGE_COLORS)]
            pygame.draw.line(screen, color, points[i], points[i + 1], 22)
            pygame.draw.circle(screen, color, points[i], 11)
    hx, hy = snake[0]
    if head_radius <= 0:
        head_radius = 28
    pygame.draw.circle(screen, (255, 0, 0), (int(hx), int(hy)), int(head_radius))
    pygame.draw.circle(screen, (255, 220, 0), (int(hx), int(hy)), max(8, int(head_radius * .82)), 5)
    eye_offset = max(8, int(head_radius * .35))
    eye_r = max(4, int(head_radius * .10))
    pygame.draw.circle(screen, WHITE, (int(hx - eye_offset * .55), int(hy - eye_offset * .45)), eye_r)
    pygame.draw.circle(screen, WHITE, (int(hx + eye_offset * .55), int(hy - eye_offset * .45)), eye_r)
    pygame.draw.circle(screen, BLACK, (int(hx - eye_offset * .55), int(hy - eye_offset * .45)), max(2, eye_r // 2))
    pygame.draw.circle(screen, BLACK, (int(hx + eye_offset * .55), int(hy - eye_offset * .45)), max(2, eye_r // 2))


# =========================================================
# RESET
# =========================================================
def reset_game():
    now = pygame.time.get_ticks()
    snake = make_snake(450, 300)
    return {
        "snake": snake,
        "direction": (1, 0),
        "stage": 1,
        "stage_eats": 0,
        "score": 0,
        "length": 150,
        "rat": random_position(),
        "next_rat_change": now + RAT_TIMES[1],
        "chicken": random_position(),
        "next_chicken_change": now + TITANOBOA_CHICKEN_LIFE,
        "egg": None,
        "egg_expires": 0,
        "game_over": False,
        "four_cobras": [],
        "user_misses": 0,
        "user_rat_expires": 0,
        "user_rat": None,
        "ai_move_times": [],
        "last_move": now,
        "user_score": 0,
        "rage_started_at": None,
        "rage_mode": False,
        "rage_targets": [],
        "rage_eat_count": 0,
        "rage_head_radius": 0,
        "final_bite_started": None,
        "victory": False,
        "victory_at": None,
        "info_tab": "instruction"
    }


game = reset_game()


# =========================================================
# TITANOBOA -> FOUR COBRAS
# =========================================================
def start_four_cobras(game):
    colors = [BLACK, (30, 80, 30), (90, 40, 120), (20, 100, 120)]
    starts = [(230, 180), (670, 180), (230, 430), (670, 430)]
    directions = [(1, 0), (-1, 0), (1, 0), (-1, 0)]
    snakes = []

    for i, (pos, direction) in enumerate(zip(starts, directions)):
        snakes.append({
            "snake": make_snake(pos[0], pos[1], direction, 32, 2.5),
            "direction": direction,
            "length": 95,
            "color": colors[i],
            "is_user": i == 0
        })

    game["stage"] = 4
    game["four_cobras"] = snakes
    game["user_misses"] = 0
    game["user_rat"] = safe_position([s["snake"] for s in snakes])
    # One shared rat remains on screen until any cobra eats it.
    game["user_rat_expires"] = 0


# =========================================================
# AI COBRA MOVEMENT
# =========================================================
def ai_choose_direction(snake, target, current_direction):
    hx, hy = snake[0]
    dx, dy = target[0] - hx, target[1] - hy
    # 4-direction grid-like movement; select the dominant axis
    if abs(dx) > abs(dy):
        wanted = (1, 0) if dx > 0 else (-1, 0)
    else:
        wanted = (0, 1) if dy > 0 else (0, -1)

    # Avoid immediate reversal
    if wanted[0] == -current_direction[0] and wanted[1] == -current_direction[1]:
        wanted = (0, 1) if current_direction[0] != 0 else (1, 0)
    return wanted


# =========================================================
# MAIN LOOP
# =========================================================
running = True

while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()
    screen.fill(WHITE)
    pygame.draw.rect(screen, RED, (0, 0, WIDTH, HEIGHT), 5)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if 950 <= mx <= 1080 and 52 <= my <= 92:
                game["info_tab"] = "instruction"
            elif 1090 <= mx <= 1225 and 52 <= my <= 92:
                game["info_tab"] = "readme"
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_r and game["game_over"]:
                game = reset_game()

    if not game["game_over"]:
        stage = game["stage"]

        # -------------------------------------------------
        # STAGE 1-3: SINGLE PLAYER EVOLUTION
        # -------------------------------------------------
        if stage in (1, 2, 3):
            keys = pygame.key.get_pressed()
            dx, dy = 0, 0

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx = -1
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx = 1

            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy = -1
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy = 1

            if stage >= 2:
                if dx != 0:
                    dy = 0
                elif dy != 0:
                    dx = 0

            if dx != 0 or dy != 0:
                mag = math.sqrt(dx * dx + dy * dy)
                game["direction"] = (dx / mag, dy / mag)

            # Movement at a controlled frame interval
            move_interval = 16
            if now - game["last_move"] >= move_interval:
                game["last_move"] = now
                head = move_snake(
                    game["snake"], game["direction"],
                    SPEEDS[stage], game["length"]
                )

                if not inside_walls(head):
                    game["game_over"] = True

                # Cobra is immune to self-collision; stages 2 and 3 are not
                if stage >= 2:
                    for segment in game["snake"][25:]:
                        if math.dist(head, segment) < BODY_WIDTHS[stage]:
                            game["game_over"] = True
                            break

                if game["length"] >= MAX_BODY_LENGTH:
                    game["game_over"] = True

            # Titanoboa: chicken moves every 1 second and lays an egg
            if stage == 3:
                if now >= game["next_chicken_change"]:
                    game["chicken"] = safe_position([game["snake"]])
                    game["egg"] = list(game["chicken"])
                    game["egg_expires"] = now + EGG_LIFE
                    game["next_chicken_change"] = now + TITANOBOA_CHICKEN_LIFE

                if game["egg"] is not None and now >= game["egg_expires"]:
                    game["egg"] = None

                # Eat egg -> immediately return to four Cobra challenge
                if game["egg"] is not None and math.dist(
                    game["snake"][0], game["egg"]
                ) < 32:
                    game["score"] += 10
                    game["egg"] = None
                    start_four_cobras(game)

            else:
                # Rat appears for the normal stage timer
                if now >= game["next_rat_change"]:
                    game["rat"] = safe_position([game["snake"]])
                    game["next_rat_change"] = now + RAT_TIMES[stage]

                if math.dist(game["snake"][0], game["rat"]) < 23:
                    game["score"] += 10
                    game["stage_eats"] += 1
                    game["length"] += GROWTH
                    game["rat"] = safe_position([game["snake"]])
                    game["next_rat_change"] = now + RAT_TIMES[stage]

                    if stage == 1 and game["stage_eats"] >= COBRA_EATS:
                        game["stage"] = 2
                        game["stage_eats"] = 0
                        game["length"] += 80
                        game["last_move"] = now
                        game["rat"] = safe_position([game["snake"]])
                        game["next_rat_change"] = now + RAT_TIMES[2]

                    elif stage == 2 and game["stage_eats"] >= ANACONDA_EATS:
                        game["stage"] = 3
                        game["stage_eats"] = 0
                        game["length"] += 150
                        game["last_move"] = now
                        game["chicken"] = safe_position([game["snake"]])
                        game["next_chicken_change"] = now + TITANOBOA_CHICKEN_LIFE
                        game["egg"] = None

        # -------------------------------------------------
        # STAGE 4: FOUR COBRAS
        # -------------------------------------------------
        elif stage == 4:
            snakes = game["four_cobras"]
            user = snakes[0]
            keys = pygame.key.get_pressed()

            # User cobra controls: arrows or WASD.
            ux, uy = 0, 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                ux = -1
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                ux = 1
            elif keys[pygame.K_UP] or keys[pygame.K_w]:
                uy = -1
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                uy = 1

            if ux or uy:
                wanted = (ux, uy)
                old = user["direction"]
                if not (wanted[0] == -old[0] and wanted[1] == -old[1]):
                    user["direction"] = wanted

            # All four cobras chase the SAME rat. No snake/body/wall
            # collisions in this final stage; crossing is allowed and
            # leaving one edge wraps the cobra to the opposite edge.
            for i, cobra in enumerate(snakes):
                snake = cobra["snake"]
                if i > 0 and not game["rage_mode"] and game["user_rat"] is not None:
                    cobra["direction"] = ai_choose_direction(
                        snake, game["user_rat"], cobra["direction"]
                    )

                if game["rage_mode"] and i > 0:
                    speed = RAGE_AI_SPEED
                else:
                    speed = 2.5 if i == 0 else 2.25

                # In rage mode the player automatically hunts the next AI Cobra.
                if game["rage_mode"] and i == 0 and game["rage_targets"]:
                    target_cobra = game["rage_targets"][0]
                    tx, ty = target_cobra["snake"][0]
                    hx, hy = snake[0]
                    vx, vy = tx - hx, ty - hy
                    distance = math.hypot(vx, vy)
                    if distance > 0:
                        cobra["direction"] = (vx / distance, vy / distance)
                    speed = 3.2
                head = move_snake(snake, cobra["direction"], speed, cobra["length"])
                head[0] %= WIDTH
                head[1] %= HEIGHT

            # Final stage rage sequence: remove rats, slow AI snakes, eat them one by one.
            if not game["rage_mode"] and game["user_score"] >= RAGE_SCORE_TARGET:
                if game["rage_started_at"] is None:
                    game["rage_started_at"] = now
                game["user_rat"] = None
                if now - game["rage_started_at"] >= RAGE_WAIT_MS:
                    game["rage_mode"] = True
                    game["rage_targets"] = [item for item in snakes[1:]]
                    game["rage_head_radius"] = 28

            if game["rage_mode"]:
                if game["final_bite_started"] is not None:
                    elapsed = now - game["final_bite_started"]
                    game["rage_head_radius"] = min(WIDTH / 2, 300 + (WIDTH / 2 - 300) * elapsed / RAGE_EAT_DURATION)
                    if elapsed >= RAGE_EAT_DURATION:
                        game["rage_head_radius"] = WIDTH / 2
                        game["victory"] = True
                        game["victory_at"] = now
                elif game["rage_targets"]:
                    target = game["rage_targets"][0]
                    if math.dist(user["snake"][0], target["snake"][0]) < 38:
                        eaten_cobra = game["rage_targets"].pop(0)
                        if eaten_cobra in snakes:
                            snakes.remove(eaten_cobra)
                        game["rage_eat_count"] += 1
                        if game["rage_eat_count"] == 1:
                            game["rage_head_radius"] = WIDTH / 6
                            user["length"] += 220
                        elif game["rage_eat_count"] == 2:
                            game["rage_head_radius"] = WIDTH / 3
                            user["length"] += 300
                        else:
                            game["final_bite_started"] = now
                            user["length"] += 450
                # No collisions or game-over checks during the rage sequence.
            else:
                # Shared rat stays until eaten; AI eating does not count as user score.
                eater = None
                if game["user_rat"] is not None:
                    for i, cobra in enumerate(snakes):
                        if math.dist(cobra["snake"][0], game["user_rat"]) < 23:
                            eater = i
                            break

                if eater is not None:
                    game["score"] += 10
                    snakes[eater]["length"] += GROWTH
                    if eater == 0:
                        game["user_score"] += 10
                        game["user_misses"] = 0
                    else:
                        game["user_misses"] += 1

                    if game["user_misses"] >= MAX_USER_MISSES and game["user_score"] < RAGE_SCORE_TARGET:
                        game["game_over"] = True
                    else:
                        game["user_rat"] = safe_position(
                            [item["snake"] for item in snakes]
                        )

    # =====================================================
    # DRAW GAME WORLD
    # =====================================================
    stage = game["stage"]

    if stage in (1, 2, 3):
        if stage == 1:
            draw_rat(*game["rat"])
            draw_cobra(game["snake"], game["direction"])
            status_text = "BLACK KING COBRA"
        elif stage == 2:
            draw_rat(*game["rat"])
            draw_anaconda(game["snake"], game["direction"])
            status_text = "RED ANACONDA"
        else:
            draw_chicken(*game["chicken"])
            if game["egg"] is not None:
                draw_egg(*game["egg"])
            draw_titanoboa(game["snake"], game["direction"])
            status_text = "BLUE TITANOBOA"

    else:
        status_text = "ANGRY COBRA" if game["rage_mode"] else "FOUR COBRAS - SURVIVAL"
        # One shared rat. It disappears permanently at 1500 player points.
        if game["user_rat"] is not None and not game["rage_mode"]:
            draw_rat(*game["user_rat"])
        for i, cobra in enumerate(game["four_cobras"]):
            if game["rage_mode"] and i == 0:
                rage_snake = [list(point) for point in cobra["snake"]]
                if game["final_bite_started"] is not None:
                    rage_snake[0] = [WIDTH // 2, HEIGHT // 2]
                draw_rage_cobra(rage_snake, cobra["direction"], game["rage_head_radius"])
            else:
                draw_cobra(cobra["snake"], cobra["direction"], color=cobra["color"])
            if not game["rage_mode"]:
                label = small_font.render("YOU" if i == 0 else f"AI-{i}", True, cobra["color"])
                hx, hy = cobra["snake"][0]
                screen.blit(label, (int(hx - label.get_width() / 2), int(hy - 38)))
        if game["rage_started_at"] is not None and not game["rage_mode"]:
            remaining = max(0, (RAGE_WAIT_MS - (now - game["rage_started_at"])) // 1000)
            countdown = font.render(f"ANGRY MODE IN: {remaining}s", True, RED)
            screen.blit(countdown, (WIDTH // 2 - countdown.get_width() // 2, 100))

    # =====================================================
    # HUD / OUTSIDE THE RED GAME BORDER
    # =====================================================
    main_screen.fill((247, 249, 252))
    # Re-draw the game area after clearing the outer window.
    main_screen.blit(screen, (GAME_X, GAME_Y))
    pygame.draw.rect(main_screen, (210, 0, 20), (GAME_X, GAME_Y, WIDTH, HEIGHT), 5)
    heading = ui_font.render("KING COBRA", True, BLACK)
    main_screen.blit(heading, (25, 20))
    score_label = font.render(f"SCORE: {game['score']}  |  YOUR SCORE: {game['user_score']}", True, BLACK)
    main_screen.blit(score_label, (220, 22))
    evaluation = font.render("EVALUATION: GENIUS HUNTER" if game["victory"] else "EVALUATION: IN PROGRESS", True, GREEN if game["victory"] else DARK_RED)
    main_screen.blit(evaluation, (720, 22))

    # Instruction / Readme tabs and information panel outside the arena.
    pygame.draw.rect(main_screen, (225, 232, 242), (950, 52, 130, 40), border_radius=7)
    pygame.draw.rect(main_screen, (225, 232, 242), (1090, 52, 135, 40), border_radius=7)
    pygame.draw.rect(main_screen, BLUE if game["info_tab"] == "instruction" else GRAY, (950, 52, 130, 40), 2, border_radius=7)
    pygame.draw.rect(main_screen, BLUE if game["info_tab"] == "readme" else GRAY, (1090, 52, 135, 40), 2, border_radius=7)
    main_screen.blit(small_font.render("Instruction", True, BLACK), (958, 63))
    main_screen.blit(small_font.render("Readme", True, BLACK), (1120, 63))

    panel = pygame.Rect(950, 108, 280, 622)
    pygame.draw.rect(main_screen, WHITE, panel, border_radius=8)
    pygame.draw.rect(main_screen, (170, 180, 195), panel, 2, border_radius=8)
    if game["info_tab"] == "instruction":
        main_screen.blit(ui_font.render("GAME DIAGRAM", True, BLACK), (970, 125))
        # Compact evolution / challenge diagram.
        nodes = [(970, 180, "KING COBRA"), (970, 255, "ANACONDA"),
                 (970, 330, "TITANOBOA"), (970, 405, "4 COBRAS"),
                 (970, 480, "ANGRY MODE"), (970, 555, "MISSION")]
        for j, (nx, ny, label) in enumerate(nodes):
            rect = pygame.Rect(nx, ny, 235, 42)
            pygame.draw.rect(main_screen, (238, 244, 252), rect, border_radius=7)
            pygame.draw.rect(main_screen, (60, 90, 140), rect, 2, border_radius=7)
            txt = small_font.render(label, True, BLACK)
            main_screen.blit(txt, (nx + (235 - txt.get_width()) // 2, ny + 11))
            if j < len(nodes) - 1:
                pygame.draw.line(main_screen, RED, (1087, ny + 43), (1087, ny + 73), 3)
                pygame.draw.polygon(main_screen, RED, [(1081, ny + 67), (1093, ny + 67), (1087, ny + 75)])
        diagram_note = ["Eat 5 rats -> evolve", "Eat 10 more rats", "Eat the red egg", "Eat 1 rat per 7", "Reach 1500 points", "Eat all 3 AI cobras"]
        for j, line in enumerate(diagram_note):
            txt = readme_font.render(line, True, DARK_RED)
            main_screen.blit(txt, (980, 224 + j * 75))
    else:
        main_screen.blit(ui_font.render("GAME README", True, BLACK), (970, 125))
        rules = [
            "1. Use Arrow Keys or WASD to move.",
            "2. King Cobra: eat 5 rats to evolve.",
            "3. Anaconda: eat 10 more rats.",
            "4. Titanoboa: eat the red egg within 0.5s.",
            "5. Four Cobras: control the Cobra marked YOU.",
            "6. Three AI Cobras chase the shared rat.",
            "7. Your Cobra must eat at least 1 rat in",
            "   every group of 7 rats or the game ends.",
            "8. AI Cobra points do not count as your score.",
            "9. At 1500 YOUR SCORE, the rat disappears.",
            "10. Wait 15 seconds for Angry Mode.",
            "11. AI Cobras slow to 0.2 speed.",
            "12. Your rainbow Cobra eats all 3 AI Cobras.",
            "13. No collisions in the final stage.",
            "14. Finish to see MISSION ACCOMPLISHED!",
            "15. Press R after Game Over to restart.",
            "16. Press ESC to quit."
        ]
        for j, line in enumerate(rules):
            txt = readme_font.render(line, True, BLACK)
            main_screen.blit(txt, (965, 165 + j * 30))

    # Stage / progress information stays outside the arena.
    if stage == 1:
        progress = f"COBRA EVOLUTION: {game['stage_eats']}/5"
    elif stage == 2:
        progress = f"ANACONDA EVOLUTION: {game['stage_eats']}/10"
    elif stage == 3:
        progress = "TITANOBOA: EAT THE RED EGG!"
    elif game["rage_mode"]:
        progress = f"AI COBRAS LEFT: {len(game['rage_targets'])}"
    else:
        progress = f"YOUR MISSES: {game['user_misses']}/7"
    progress_text = font.render(progress, True, BLACK)
    main_screen.blit(progress_text, (GAME_X + 20, GAME_Y + 15))

    if stage == 3:
        hint = small_font.render("Chicken changes place every 1s | Red egg lasts 0.5s", True, DARK_RED)
        main_screen.blit(hint, (GAME_X + 20, GAME_Y + 48))
    elif stage == 4 and not game["rage_mode"]:
        hint = small_font.render("Control YOUR Cobra with Arrow keys / WASD", True, DARK_RED)
        main_screen.blit(hint, (GAME_X + 20, GAME_Y + 48))

    # =====================================================
    # GAME OVER SCREEN
    # =====================================================
    if game["game_over"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 205))
        screen.blit(overlay, (0, 0))

        title = big_font.render("GAME OVER", True, RED)
        final = font.render(f"FINAL SCORE: {game['score']}", True, BLACK)
        restart = font.render("Press R to Restart", True, BLACK)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 220))
        screen.blit(final, (WIDTH // 2 - final.get_width() // 2, 300))
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 350))

    if game["victory"]:
        # Large final Cobra head covers the arena as the final bite completes.
        victory_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        victory_overlay.fill((10, 10, 20, 115))
        screen.blit(victory_overlay, (0, 0))
        mission = big_font.render("MISSION ACCOMPLISHED", True, YELLOW)
        genius = ui_font.render("YOU ARE A GENIUS HUNTER!", True, WHITE)
        screen.blit(mission, (WIDTH // 2 - mission.get_width() // 2, HEIGHT // 2 - 40))
        screen.blit(genius, (WIDTH // 2 - genius.get_width() // 2, HEIGHT // 2 + 30))
        main_screen.blit(screen, (GAME_X, GAME_Y))
        pygame.draw.rect(main_screen, RED, (GAME_X, GAME_Y, WIDTH, HEIGHT), 5)

    # Composite the arena (including Game Over / victory overlays) into the window.
    main_screen.blit(screen, (GAME_X, GAME_Y))
    pygame.draw.rect(main_screen, RED, (GAME_X, GAME_Y, WIDTH, HEIGHT), 5)
    pygame.display.flip()

pygame.quit()

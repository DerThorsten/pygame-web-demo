"""Package Python: a python that eats packages from emscripten-forge.

It plays itself until you click. Then it follows the mouse (or use the arrow
keys). Do not bite yourself. F shows the frames per second.

The same code runs natively and in the browser.
"""

import math
import random
import sys
from pathlib import Path

import pygame

WIDTH, HEIGHT = 960, 540
STEP = 5  # distance between two circles of the body
SPEED, TURN = 210, 3.6  # pixels and radians per second
# Bauhaus: paper, black and the three primary colours, all flat
RED, YELLOW, BLUE = (214, 48, 38), (244, 190, 0), (30, 80, 160)
INK, WHITE, PAPER = (22, 22, 22), (250, 247, 238), (238, 230, 208)
HERE = Path(__file__).parent
LOGOS = HERE / "logos"  # one picture per package: <name>.png
NAMES = sorted(path.stem for path in LOGOS.glob("*.png"))

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Package Python")
clock = pygame.time.Clock()
scene = pygame.Surface((WIDTH, HEIGHT))
tiny, plain = pygame.font.Font(None, 20), pygame.font.Font(None, 26)  # for the many words of the about page
small, digits, big, label = (pygame.font.Font(HERE / "LilitaOne-Regular.ttf", size) for size in (22, 32, 46, 48))
circle = getattr(pygame.draw, "aacircle", pygame.draw.circle)  # smooth edges, if there


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def make_background():
    """paper with a few pale shapes: drawn twice as big, scaled down"""
    surface = pygame.Surface((2 * WIDTH, 2 * HEIGHT))
    surface.fill(PAPER)
    pygame.draw.circle(surface, mix(PAPER, YELLOW, 0.22), (1500, 560), 430)
    pygame.draw.polygon(surface, mix(PAPER, RED, 0.16), [(0, 1080), (0, 470), (640, 1080)])
    pygame.draw.rect(surface, mix(PAPER, BLUE, 0.2), (560, 0, 300, 300))
    pygame.draw.circle(surface, mix(PAPER, INK, 0.1), (1500, 560), 430, 6)
    for i in range(5):
        pygame.draw.line(surface, mix(PAPER, INK, 0.12), (1060 + 44 * i, 0), (1920, 860 - 44 * i), 6)
    return pygame.transform.smoothscale(surface, (WIDTH, HEIGHT))


def make_box(name):
    """a package: its logo over its name, with a hard shadow. Drawn three times as big, scaled down"""
    logo = pygame.image.load(LOGOS / f"{name}.png").convert_alpha()
    logo = pygame.transform.smoothscale_by(logo, min(240 / logo.get_width(), 150 / logo.get_height()))
    color = (RED, YELLOW, BLUE)[sum(map(ord, name)) % 3]
    text = label.render(name, True, INK if color == YELLOW else WHITE)
    w, h = max(logo.get_width(), text.get_width()) + 60, 252
    # an empty rim of 9 around it: only then the edges stay smooth when the box is turned
    surface = pygame.Surface((w + 36, h + 36), pygame.SRCALPHA)
    pygame.draw.rect(surface, INK, (27, 27, w, h))
    pygame.draw.rect(surface, WHITE, (9, 9, w, h))
    pygame.draw.rect(surface, color, (9, 195, w, 66))
    pygame.draw.rect(surface, INK, (9, 9, w, h), 9)
    surface.blit(logo, logo.get_rect(center=(9 + w // 2, 106)))
    surface.blit(text, text.get_rect(center=(9 + w // 2, 225)))
    return pygame.transform.smoothscale(surface, (surface.get_width() // 3, surface.get_height() // 3))


def wrap(pos):
    return pygame.Vector2(pos.x % WIDTH, pos.y % HEIGHT)


def gap(a, b):
    """from b to a, the short way: the edges of the window are joined"""
    return pygame.Vector2((a.x - b.x + WIDTH / 2) % WIDTH - WIDTH / 2, (a.y - b.y + HEIGHT / 2) % HEIGHT - HEIGHT / 2)


def dot(color, pos, radius):
    """a circle; one that leaves the window at an edge comes in at the other one"""
    x, y = pos.x % WIDTH, pos.y % HEIGHT
    circle(scene, color, (x, y), radius)
    if x < radius + 4 or x > WIDTH - radius - 4:
        circle(scene, color, (x + (WIDTH if x < WIDTH / 2 else -WIDTH), y), radius)
    if y < radius + 4 or y > HEIGHT - radius - 4:
        circle(scene, color, (x, y + (HEIGHT if y < HEIGHT / 2 else -HEIGHT)), radius)


def make_about():
    """the about page: what this is, and whose logos these are"""
    lines = [(big, "PACKAGE PYTHON", INK), (tiny, "", INK),
             (plain, "A pygame-ce game that runs on the desktop and in the browser.", INK),
             (plain, "In the browser every package comes from emscripten-forge.", INK),
             (plain, "", INK),
             (plain, "emscripten-forge.org     github.com/DerThorsten/pygame-web-demo", BLUE),
             (plain, "", INK),
             (plain, "All packages you see can be installed with emscripten-forge.", INK),
             (plain, "The logos belong to their projects.", INK),
             (plain, "See LOGOS.md in github.com/DerThorsten/pygame-web-demo for their licences.", INK),
             (plain, "The font is Lilita One by Juan Montoreano (SIL Open Font License).", INK), (tiny, "", INK)]
    line = ""
    # for name in NAMES:  # all names, as many as fit into a line
    #     if tiny.size(line + name)[0] > 760:
    #         lines.append((tiny, line, INK))
    #         line = ""
    #     line += name + "   "
    # lines += [(tiny, line, INK), (tiny, "", INK), (small, "CLICK TO GO ON", RED)]
    height = sum(font.get_linesize() for font, _, _ in lines) + 60
    surface = pygame.Surface((860, height), pygame.SRCALPHA)
    pygame.draw.rect(surface, INK, (10, 10, 850, height - 10))
    pygame.draw.rect(surface, WHITE, (0, 0, 850, height - 10))
    pygame.draw.rect(surface, INK, (0, 0, 850, height - 10), 3)
    y = 25
    for font, text, color in lines:
        text = font.render(text, True, color)
        surface.blit(text, text.get_rect(midtop=(425, y)))
        y += font.get_linesize()
    return surface


ABOUT = pygame.Rect(WIDTH - 136, 32, 116, 40)  # the button
background = make_background()
about = make_about()
boxes_sprites = {}
# the pattern of the python: blue, with a yellow and a red band in turns
COLORS = [BLUE if (i + 5) % 11 > 2 else (YELLOW, RED)[(i + 5) // 11 % 2] for i in range(600)]


class Game:
    def __init__(self):
        self.show_fps = self.about = False
        self.reset()

    def reset(self):
        self.playing = self.use_keys = False  # False: it plays itself
        self.head = pygame.Vector2(WIDTH * 0.3, HEIGHT * 0.55)
        self.angle = 0.0
        self.length = self.grown = 170.0  # length follows grown
        self.trail = [self.head - (i * STEP, 0) for i in range(40, 0, -1)]  # the oldest first
        self.boxes, self.particles, self.texts, self.bulges, self.left = [], [], [], [], []
        self.score = 0
        self.time = self.dead = self.shake = self.bump = 0.0
        self.look = pygame.Vector2(1, 0)
        while len(self.boxes) < 4:
            self.spawn()

    def spawn(self):
        if not self.left:  # every package once, then all of them again
            self.left = [n for n in NAMES if all(n != box["name"] for box in self.boxes)]
            random.shuffle(self.left)
        name = self.left.pop()
        for _ in range(100):
            pos = pygame.Vector2(random.uniform(100, WIDTH - 100), random.uniform(130, HEIGHT - 90))
            if all(gap(pos, p).length() > 140 for p in self.trail[::4] + [b["pos"] for b in self.boxes]):
                break
        self.boxes.append({"name": name, "pos": pos, "age": 0.0, "phase": random.uniform(0, 6)})

    # --- steering -------------------------------------------------------
    def turn_to(self, target):
        """how far to turn to face target, in -pi .. pi"""
        to = gap(target, self.head)
        return (math.atan2(to.y, to.x) - self.angle + math.pi) % math.tau - math.pi

    def steer(self):
        if not self.playing:
            return self.autopilot()
        keys = pygame.key.get_pressed()
        key = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        mouse = pygame.Vector2(pygame.mouse.get_pos())
        if key or self.use_keys or gap(mouse, self.head).length() < 30:
            return key
        return max(-1.0, min(1.0, self.turn_to(mouse) * 4))

    def autopilot(self):
        box = min(self.boxes, key=lambda box: gap(box["pos"], self.head).length())
        distance = gap(box["pos"], self.head).length()
        turn = self.turn_to(box["pos"])
        want = max(-1.0, min(1.0, turn * 4))
        if distance < 130 and abs(turn) > 1.1:
            want = 0.0  # too close to turn to it: straight on, and come back
        # the way that stays free the longest (the first one of equals);
        # free up to a bit behind the box is free enough
        need = max(12, int(distance / 14) + 4)
        body = [wrap(p) for p in self.trail[:-12:3]]
        return max((want, 0.0, 1.0, -1.0), key=lambda steer: min(need, self.free_steps(steer, body)))

    def free_steps(self, steer, body, steps=24, size=14):
        """how many steps ahead are free of the body"""
        pos, angle = wrap(self.head), self.angle
        for step in range(steps):
            angle += steer * TURN * size / SPEED
            pos = wrap(pos + (math.cos(angle) * size, math.sin(angle) * size))
            if any(p.distance_squared_to(pos) < 1300 for p in body):
                return step
        return steps

    # --- one step of the game --------------------------------------------
    def update(self, dt):
        self.time += dt
        self.shake = max(0.0, self.shake - 4 * dt)
        self.bump = max(0.0, self.bump - 4 * dt)
        for box in self.boxes:
            box["age"] += dt
        for particle in self.particles:
            particle["life"] -= dt
            particle["velocity"] *= 1 - 1.5 * dt
            particle["velocity"].y += 300 * dt
            particle["pos"] += particle["velocity"] * dt
        self.particles = [p for p in self.particles if p["life"] > 0]
        for text in self.texts:
            text["age"] += dt
            text["pos"].y -= 45 * dt
        self.texts = [t for t in self.texts if t["age"] < 1.2]
        if self.dead:
            self.dead += dt
            if self.dead > 3.2:
                self.reset()
            return

        self.angle += self.steer() * TURN * dt
        direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        # (head and trail are not wrapped: the python just goes on, and is drawn wrapped)
        self.head += direction * (SPEED + 2 * min(self.score, 30)) * dt
        while self.head.distance_to(self.trail[-1]) >= STEP:
            self.trail.append(self.trail[-1] + (self.head - self.trail[-1]).normalize() * STEP)
        self.length += (self.grown - self.length) * min(1.0, 3 * dt)
        del self.trail[: -int(self.length / STEP) - 2]
        self.bulges = [s + 240 * dt for s in self.bulges if s < self.length]

        for box in self.boxes:
            if gap(box["pos"], self.head).length() < 52 and box["age"] > 0.3:
                self.eat(box)
        if any(gap(p, self.head).length() < 23 for p in self.trail[:-18:2]):
            self.die()

    def eat(self, box):
        self.boxes.remove(box)
        self.spawn()
        self.score += 1
        self.grown += 38
        self.bulges.append(0.0)
        self.shake = self.bump = 1.0
        text = small.render("+ " + box["name"], True, INK)
        self.texts.append({"surface": text, "pos": box["pos"] - (0, 50), "age": 0.0})
        for _ in range(26):
            velocity = pygame.Vector2(random.uniform(80, 380), 0).rotate(random.uniform(0, 360))
            self.burst(box["pos"], velocity, random.uniform(3, 6),
                       random.choice([RED, YELLOW, BLUE, INK]))

    def burst(self, pos, velocity, radius, color):
        life = random.uniform(0.5, 1.3)
        self.particles.append({"pos": wrap(pos), "velocity": velocity, "radius": radius,
                               "color": color, "life": life, "full": life, "square": radius < 4.5})

    def die(self):
        self.dead = 0.001
        self.shake = 2.0
        for i, (pos, radius) in enumerate(self.body()):
            velocity = pygame.Vector2(random.uniform(40, 300), 0).rotate(random.uniform(0, 360))
            self.burst(pos, velocity + (0, -120), radius, COLORS[i])

    # --- drawing ----------------------------------------------------------
    def body(self):
        """the circles of the body, from the head: (position, radius)"""
        trail = self.trail
        count = len(trail) - 1
        part = 1 - self.head.distance_to(trail[-1]) / STEP  # the trail has steps, the body glides
        circles = [(self.head, 20.0)]
        for i in range(1, count):
            s = i * STEP
            radius = 17 * min(1.0, ((count - i) / (0.3 * count)) ** 0.7)
            for bulge in self.bulges:
                radius += 6 * math.exp(-((s - bulge) / 22) ** 2)
            circles.append((trail[-i].lerp(trail[-i - 1], part), max(5.0, radius)))
        return circles

    def draw_python(self):
        body = self.body()
        for pos, radius in reversed(body):
            dot(INK, pos, radius + 3.5)
        head = wrap(self.head)
        direction = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        side = pygame.Vector2(-direction.y, direction.x)
        tongue = max(0.0, math.sin(self.time * 2.6)) ** 12 * 22  # a flick now and then
        if tongue > 1:
            tip = head + direction * (18 + tongue)
            pygame.draw.line(scene, RED, head, tip, 3)
            for fork in (-1, 1):
                pygame.draw.line(scene, RED, tip, tip + direction * 6 + side * 5 * fork, 3)
        for i in range(len(body) - 1, -1, -1):  # the head last, it is on top
            dot(COLORS[i], body[i][0], body[i][1])
        # eyes that look at the next meal, and blink
        to = min((gap(box["pos"], head) for box in self.boxes), key=pygame.Vector2.length)
        if to.length() > 1:
            self.look += (to.normalize() - self.look) * 0.15
        for eye in (-1, 1):
            pos = head + direction * 6 + side * 10.5 * eye
            if self.time % 3.7 < 0.12:
                pygame.draw.line(scene, INK, pos - direction * 5, pos + direction * 5, 2)
            else:
                dot(INK, pos, 7.5)
                dot(WHITE, pos, 6)
                dot(INK, pos + self.look * 2.5, 3)

    def draw(self):
        scene.blit(background, (0, 0))
        for box in self.boxes:
            sprite = boxes_sprites.get(box["name"]) or boxes_sprites.setdefault(box["name"], make_box(box["name"]))
            t = min(1.0, box["age"] / 0.4) - 1
            scale = 1 + 2.7 * t**3 + 1.7 * t**2  # pops in, a bit too far, and back
            wobble = math.sin(self.time * 2 + box["phase"])
            sprite = pygame.transform.rotozoom(sprite, 5 * wobble, max(0.01, scale))
            scene.blit(sprite, sprite.get_rect(center=box["pos"] + (0, 4 * wobble)))
        if not self.dead:
            self.draw_python()
        for particle in self.particles:
            size = particle["radius"] * particle["life"] / particle["full"]
            if particle["square"]:
                pygame.draw.rect(scene, particle["color"], (particle["pos"] - (size, size), (2 * size, 2 * size)))
            else:
                (circle if size > 4 else pygame.draw.circle)(scene, particle["color"], particle["pos"], size)
        for text in self.texts:
            text["surface"].set_alpha(int(255 * min(1.0, 2.4 - 2 * text["age"])))
            scene.blit(text["surface"], text["surface"].get_rect(center=text["pos"]))

        # the score: a red disc that jumps with every meal
        circle(scene, INK, (60, 56), 34 + 8 * self.bump)
        circle(scene, RED, (56, 52), 34 + 8 * self.bump)
        number = digits.render(str(self.score), True, WHITE)
        scene.blit(number, number.get_rect(center=(56, 54)))
        scene.blit(small.render("PACKAGES INSTALLED", True, INK), (106, 44))
        if self.dead:
            self.message("DEPENDENCY CYCLE DETECTED", big, INK, HEIGHT // 2 - 20, self.dead * 3)
            self.message(f"{self.score} PACKAGES INSTALLED", small, RED, HEIGHT // 2 + 26, self.dead * 3 - 1)
        elif not self.playing:
            pulse = 0.6 + 0.4 * math.sin(self.time * 3)
            self.message("CLICK TO PLAY: THE PYTHON FOLLOWS YOUR MOUSE", small, INK, HEIGHT - 30, pulse)
        if self.show_fps:
            scene.blit(small.render(f"{clock.get_fps():.0f} fps", True, INK), (WIDTH - 270, 44))
        pygame.draw.rect(scene, INK, ABOUT.move(4, 4))
        pygame.draw.rect(scene, YELLOW, ABOUT)
        pygame.draw.rect(scene, INK, ABOUT, 3)
        text = small.render("ABOUT", True, INK)
        scene.blit(text, text.get_rect(center=ABOUT.center))
        if self.about:
            scene.blit(about, about.get_rect(center=(WIDTH // 2 + 5, HEIGHT // 2 + 5)))

        shake = 0 if self.about else self.shake**2 * 5
        screen.blit(scene, (random.uniform(-shake, shake), random.uniform(-shake, shake)))
        pygame.display.flip()

    def message(self, text, font, color, y, alpha):
        surface = font.render(text, True, color)
        surface.set_alpha(int(255 * max(0.0, min(1.0, alpha))))
        scene.blit(surface, surface.get_rect(center=(WIDTH // 2, y)))


game = Game()


def frame(_=None):
    """one frame; False ends the game"""
    dt = min(clock.tick(60) / 1000, 0.05)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            return False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_f:
            game.show_fps = not game.show_fps
        elif game.about or (event.type == pygame.MOUSEBUTTONDOWN and ABOUT.collidepoint(event.pos)):
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                game.about = not game.about  # the game waits while the about page is open
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
            game.playing = True  # take over the python as it is
            game.use_keys = event.type == pygame.KEYDOWN
        elif event.type == pygame.MOUSEMOTION:
            game.use_keys = False
    if not game.about:
        game.update(dt)
    game.draw()


if sys.platform == "emscripten":
    import pyjs

    pyjs.set_main_loop_callback(frame)  # the browser calls frame, once per picture
else:
    while frame() is not False:
        pass

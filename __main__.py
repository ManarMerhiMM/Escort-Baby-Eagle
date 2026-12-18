import math
from collections import deque

import pgzrun
import pygame

WIDTH = 640
HEIGHT = 360
TITLE = "Escort Baby Eagle"

LEVELS = ("Level 1", "Level 2", "Level 3")

WINDOW_MUSIC = {
    "Menu": "menu_music",
    "Controls": "menu_music",
    "Defeat": "menu_music",
    "Level 1": "battle_music",
    "Level 2": "battle_music",
    "Level 3": "boss_music",
}

WINDOW_BACKGROUNDS = {
    "Menu": "backgrounds/bg_menu",
    "Controls": "backgrounds/bg_controls",
    "Level 1": "backgrounds/bg_village",
    "Level 2": "backgrounds/bg_castle",
    "Level 3": "backgrounds/bg_boss_room",
}

PLUM = (48, 16, 40)
RED = (160, 48, 40)
ORANGE = (240, 136, 48)
GOLD = (248, 208, 104)
CREAM = (240, 200, 160)

BUTTON_WIDTH = 120
BUTTON_HEIGHT = 50
BUTTON_GAP = 12
MENU_TOP = 120

BUTTON_COLOR = PLUM
BUTTON_HOVER_COLOR = RED
BORDER_COLOR = ORANGE
BORDER_HOVER_COLOR = GOLD
TEXT_COLOR = CREAM
TEXT_HOVER_COLOR = "white"

MUSIC_ON_COLOR = ORANGE
MUSIC_ON_HOVER_COLOR = GOLD
MUSIC_OFF_COLOR = PLUM
MUSIC_OFF_HOVER_COLOR = RED
MUSIC_RADIUS = 22

FLOOR = Rect((33, 85), (575, 242))
WALK_AREA = FLOOR.inflate(-16, 0)
LEVEL_START = (140, 215)
MAX_FRAME_TIME = 0.05

FRAME_COUNT = 4
IDLE_FPS = 4
WALK_FPS = 8

LEON_SPEED = 100
FIRE_DELAY = 0.4
MAGAZINE_SIZE = 8
RELOAD_TIME = 1.8

BULLET_IMAGE = "projectiles/bullet/projectile_bullet"
BULLET_SPEED = 450
MUZZLE_X = 12
MUZZLE_Y = 18

ASHLEY_DELAY = 0.75
ASHLEY_REACTION = 0.3
ASHLEY_GAP = 30
ASHLEY_SPEED = LEON_SPEED * 1.3
ASHLEY_MIN_DISTANCE = min(14, ASHLEY_GAP / 2)
ASHLEY_STOP_TIME = 0.1
CLEAR_ABOVE = 23
CLEAR_BELOW = 17
BODY_TOP = 25
BODY_BOTTOM = 6
BODY_SIDE = 6
FALL_TIME = 0.3
DEATH_PAUSE = 3


def menu_button(row):
    x = (WIDTH - BUTTON_WIDTH) // 2
    y = MENU_TOP + row * (BUTTON_HEIGHT + BUTTON_GAP)
    return Rect((x, y), (BUTTON_WIDTH, BUTTON_HEIGHT))


play_button = menu_button(0)
controls_button = menu_button(1)
exit_button = menu_button(2)
back_button = Rect(
    (20, HEIGHT - BUTTON_HEIGHT - 10),
    (BUTTON_WIDTH - 20, BUTTON_HEIGHT),
)

MUSIC_POS = (WIDTH // 2, exit_button.bottom + BUTTON_GAP + MUSIC_RADIUS)

window = "Menu"
music_track = WINDOW_MUSIC[window]
enable_music = True
mouse_pos = (0, 0)
hovered_button = None

leon = None
ashley = None
bullets = []


def clamp(value, low, high):
    return min(max(value, low), high)


class Character(Actor):
    def __init__(self, name, pos):
        super().__init__(f"{name}_idle_right_1", pos, ("center", "bottom"))
        self.name = name
        self.facing = 1
        self.action = "idle"
        self.action_time = 0

    def animate(self, action, dt):
        if action == self.action:
            self.action_time += dt
        else:
            self.action = action
            self.action_time = 0

        fps = WALK_FPS if action == "walk" else IDLE_FPS
        frame = int(self.action_time * fps) % FRAME_COUNT + 1
        side = "right" if self.facing > 0 else "left"
        self.image = f"{self.name}_{action}_{side}_{frame}"

    def move_toward(self, x, y, speed, dt):
        distance = math.hypot(x - self.x, y - self.y)
        step = speed * dt
        if distance <= step:
            self.pos = (x, y)
            return True
        self.x += (x - self.x) * step / distance
        self.y += (y - self.y) * step / distance
        return False


class Leon(Character):
    def __init__(self, pos):
        super().__init__("leon/hero", pos)
        self.ammo = MAGAZINE_SIZE
        self.fire_wait = 0
        self.reload_left = 0
        self.vertical = 0

    def update(self, dt):
        self.fire_wait = max(0, self.fire_wait - dt)
        if self.reload_left > 0:
            self.continue_reload(dt)
        else:
            self.walk(dt)

    def walk(self, dt):
        dx = keyboard.d - keyboard.a
        dy = keyboard.s - keyboard.w
        self.vertical = dy
        if not dx and not dy:
            self.animate("idle", dt)
            return

        step = LEON_SPEED * dt / math.hypot(dx, dy)
        x = self.x + dx * step
        y = self.y + dy * step
        self.x = clamp(x, WALK_AREA.left, WALK_AREA.right)
        self.y = clamp(y, WALK_AREA.top, WALK_AREA.bottom)
        if dx:
            self.facing = dx
        self.animate("walk", dt)

    def shoot(self):
        if self.reload_left > 0 or self.fire_wait > 0:
            return
        if self.ammo == 0:
            sounds.leon.gun_empty.play()
            return

        self.ammo -= 1
        self.fire_wait = FIRE_DELAY
        muzzle = (self.x + self.facing * MUZZLE_X, self.y - MUZZLE_Y)
        bullets.append(Bullet(muzzle, self.facing))
        sounds.leon.gunshot.play()

    def reload(self):
        if self.reload_left > 0 or self.ammo == MAGAZINE_SIZE:
            return
        self.reload_left = RELOAD_TIME
        sounds.leon.gun_reload.play()

    def continue_reload(self, dt):
        self.reload_left = max(0, self.reload_left - dt)
        if self.reload_left == 0:
            self.ammo = MAGAZINE_SIZE
            self.animate("idle", dt)
            return
        progress = 1 - self.reload_left / RELOAD_TIME
        self.image = f"leon/reload_{int(progress * FRAME_COUNT) + 1}"


class Ashley(Character):
    def __init__(self, pos):
        super().__init__("ashley/ashley", pos)
        self.alive = True
        self.time = 0
        self.trail = deque()
        self.footstep = leon.pos
        self.waiting = True
        self.dodging = False
        self.notice_time = 0
        self.still_time = ASHLEY_STOP_TIME

    def update(self, dt):
        old_x, old_y = self.pos
        new_footstep = self.track_leon(dt)

        if self.is_in_the_way():
            self.notice_time += dt
            if self.notice_time >= ASHLEY_REACTION:
                self.dodging = True
        else:
            self.notice_time = 0

        if self.dodging:
            self.get_behind_leon(dt)
        else:
            self.follow_footsteps(new_footstep, dt)

        if self.pos == (old_x, old_y):
            self.still_time += dt
        else:
            self.still_time = 0

        if self.still_time >= ASHLEY_STOP_TIME:
            self.look(leon.x - self.x, 3)
            self.animate("idle", dt)
        else:
            self.look(self.x - old_x, abs(self.y - old_y) / 2)
            self.animate("walk", dt)

    def look(self, dx, minimum):
        if abs(dx) > minimum:
            self.facing = 1 if dx > 0 else -1

    def track_leon(self, dt):
        self.time += dt
        newest = self.trail[-1][1] if self.trail else self.footstep
        if leon.pos != newest:
            self.trail.append((self.time, leon.pos))

        new_footstep = False
        while self.trail and self.trail[0][0] <= self.time - ASHLEY_DELAY:
            self.footstep = self.trail.popleft()[1]
            new_footstep = True
        return new_footstep

    def follow_footsteps(self, new_footstep, dt):
        distance = math.dist(self.pos, leon.pos)
        if distance <= ASHLEY_GAP:
            self.waiting = True
        elif new_footstep or not self.trail:
            if distance >= math.dist(self.footstep, leon.pos):
                self.waiting = False

        if not self.waiting and not self.notice_time:
            self.move_toward(*self.footstep, ASHLEY_SPEED, dt)

    def is_in_front(self):
        return (self.x - leon.x) * leon.facing > 1

    def is_in_the_way(self):
        distance = math.dist(self.pos, leon.pos)
        if not self.is_in_front():
            return distance < ASHLEY_MIN_DISTANCE

        above = leon.y - CLEAR_ABOVE
        below = leon.y + CLEAR_BELOW
        return distance <= ASHLEY_GAP or above < self.y < below

    def clear_row(self):
        above = leon.y - CLEAR_ABOVE
        below = leon.y + CLEAR_BELOW
        if above < WALK_AREA.top:
            return below
        if below > WALK_AREA.bottom:
            return above
        if leon.vertical:
            return above if leon.vertical > 0 else below
        return min(above, below, key=lambda row: abs(row - self.y))

    def get_behind_leon(self, dt):
        row = self.clear_row()
        x = leon.x - leon.facing * ASHLEY_GAP
        y = leon.y
        if not WALK_AREA.left <= x <= WALK_AREA.right:
            x = leon.x
            y = row

        if self.is_in_front():
            self.sidestep(x, row, dt)
            arrived = False
        else:
            arrived = self.move_toward(x, y, ASHLEY_SPEED, dt)

        let_him_pass = leon.action == "walk" and not self.is_in_the_way()
        if arrived or let_him_pass:
            self.dodging = False
            self.waiting = True
            self.trail.clear()
            self.footstep = leon.pos

    def sidestep(self, x, row, dt):
        step = ASHLEY_SPEED * dt
        dy = clamp(row - self.y, -step, step)
        step -= abs(dy)
        self.x += clamp(x - self.x, -step, step)
        self.y += dy

    def is_hit_by(self, bullet):
        left, right = sorted((bullet.old_x, bullet.x))
        in_reach = left - BODY_SIDE < self.x < right + BODY_SIDE
        return in_reach and BODY_BOTTOM < self.y - bullet.y < BODY_TOP

    def die(self, direction):
        self.alive = False
        stop_music()
        sounds.ashley.ashley_death.play()
        animate(self, duration=FALL_TIME, angle=-90 * direction)
        clock.schedule_unique(restart_level, DEATH_PAUSE)


class Bullet(Actor):
    def __init__(self, pos, facing):
        super().__init__(BULLET_IMAGE, pos)
        self.facing = facing
        self.old_x = self.x
        self.spent = False

    def update(self, dt):
        self.old_x = self.x
        self.x += self.facing * BULLET_SPEED * dt
        if not FLOOR.left < self.x < FLOOR.right:
            self.spent = True
        if ashley.alive and ashley.is_hit_by(self):
            self.spent = True
            ashley.die(self.facing)


def button_at(pos):
    if window == "Controls":
        return "back" if back_button.collidepoint(pos) else None
    if window != "Menu":
        return None
    if play_button.collidepoint(pos):
        return "play"
    if controls_button.collidepoint(pos):
        return "controls"
    if exit_button.collidepoint(pos):
        return "exit"
    if math.dist(pos, MUSIC_POS) <= MUSIC_RADIUS:
        return "music"
    return None


def set_hovered_button(name):
    global hovered_button
    hovered_button = name
    if name:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
    else:
        pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)


def get_music():
    return sounds.load("../music/" + music_track)


def play_music():
    if enable_music:
        get_music().play(-1)


def stop_music():
    get_music().stop()


def start_level():
    global leon, ashley

    x, y = LEVEL_START
    leon = Leon((x, y))
    ashley = Ashley((x - ASHLEY_GAP, y))
    bullets.clear()


def restart_level():
    sounds.ashley.ashley_death.stop()
    start_level()
    play_music()


def change_window(new_window):
    global window, music_track

    window = new_window
    set_hovered_button(button_at(mouse_pos))
    clock.unschedule(restart_level)
    sounds.leon.gun_reload.stop()
    sounds.ashley.ashley_death.stop()
    if window in LEVELS:
        start_level()

    new_track = WINDOW_MUSIC[new_window]
    if new_track != music_track:
        stop_music()
        music_track = new_track
        play_music()


def exit_game():
    quit()


def draw_button(rect, label, name):
    if hovered_button == name:
        fill = BUTTON_HOVER_COLOR
        border = BORDER_HOVER_COLOR
        text = TEXT_HOVER_COLOR
    else:
        fill = BUTTON_COLOR
        border = BORDER_COLOR
        text = TEXT_COLOR

    screen.draw.filled_rect(rect, fill)
    screen.draw.rect(rect, border)
    screen.draw.text(label, center=rect.center, fontsize=28, color=text)


def draw_music_button():
    x, y = MUSIC_POS
    hovered = hovered_button == "music"
    border = BORDER_HOVER_COLOR if hovered else BORDER_COLOR

    if enable_music:
        fill = MUSIC_ON_HOVER_COLOR if hovered else MUSIC_ON_COLOR
        note = PLUM
    else:
        fill = MUSIC_OFF_HOVER_COLOR if hovered else MUSIC_OFF_COLOR
        note = TEXT_HOVER_COLOR if hovered else TEXT_COLOR

    screen.draw.filled_circle(MUSIC_POS, MUSIC_RADIUS, fill)
    screen.draw.circle(MUSIC_POS, MUSIC_RADIUS, border)

    screen.draw.filled_circle((x - 7, y + 8), 4, note)
    screen.draw.filled_circle((x + 6, y + 8), 4, note)
    screen.draw.filled_rect(Rect((x - 5, y - 10), (2, 18)), note)
    screen.draw.filled_rect(Rect((x + 8, y - 10), (2, 18)), note)
    screen.draw.filled_rect(Rect((x - 5, y - 10), (15, 4)), note)

    if not enable_music:
        for offset in range(-1, 2):
            start = (x - 14 + offset, y + 14)
            end = (x + 14 + offset, y - 14)
            screen.draw.line(start, end, note)


def draw_menu():
    draw_button(play_button, "Play", "play")
    draw_button(controls_button, "Controls", "controls")
    draw_button(exit_button, "Exit", "exit")
    draw_music_button()


def draw_ammo():
    panel = Rect((10, HEIGHT - 28), (MAGAZINE_SIZE * 10 + 12, 22))
    screen.draw.filled_rect(panel, PLUM)
    screen.draw.rect(panel, ORANGE)

    if leon.reload_left > 0:
        text = "Reloading"
    elif leon.ammo == 0:
        text = "R to reload"
    else:
        for i in range(leon.ammo):
            screen.blit(BULLET_IMAGE, (panel.x + 5 + i * 10, panel.y + 5))
        return
    screen.draw.text(text, center=panel.center, fontsize=20, color=CREAM)


def draw_level():
    for character in sorted((ashley, leon), key=lambda actor: actor.y):
        character.draw()
    for bullet in bullets:
        bullet.draw()
    draw_ammo()


def update(dt):
    if window not in LEVELS:
        return

    dt = min(dt, MAX_FRAME_TIME)
    if ashley.alive:
        leon.update(dt)
        ashley.update(dt)
    else:
        leon.animate("idle", dt)
    for bullet in bullets:
        bullet.update(dt)
    bullets[:] = [bullet for bullet in bullets if not bullet.spent]


def draw():
    screen.blit(WINDOW_BACKGROUNDS[window], (0, 0))

    if window == "Menu":
        draw_menu()
    elif window == "Controls":
        draw_button(back_button, "Back", "back")
    elif window in LEVELS:
        draw_level()


def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

    button_under_mouse = button_at(pos)
    if button_under_mouse != hovered_button:
        set_hovered_button(button_under_mouse)
        if hovered_button:
            sounds.ui.hover.play()


def on_mouse_down(pos, button):
    global enable_music

    if button != mouse.LEFT:
        return

    clicked = button_at(pos)
    if clicked is None:
        return

    sounds.ui.click.play()

    if clicked == "play":
        change_window("Level 1")
    elif clicked == "controls":
        change_window("Controls")
    elif clicked == "back":
        change_window("Menu")
    elif clicked == "exit":
        clock.schedule_unique(exit_game, 0.25)
    elif clicked == "music":
        enable_music = not enable_music
        if enable_music:
            play_music()
        else:
            stop_music()


def on_key_down(key):
    if key == keys.ESCAPE:
        change_window("Menu")
    elif window in LEVELS and ashley.alive:
        if key == keys.SPACE:
            leon.shoot()
        elif key == keys.R:
            leon.reload()


play_music()

pgzrun.go()
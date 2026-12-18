import math
import random
from collections import deque

import pgzrun
import pygame

WIDTH = 1280
HEIGHT = 720
TITLE = "Escort Baby Eagle"

LEVELS = ("Level 1", "Level 2", "Level 3")

LEVEL_WAVES = {
    "Level 1": (3, 4),
    "Level 2": (4, 5),
    "Level 3": (4, 5),
}

WAVE_ZOMBIES = {
    "Level 1": (2, 4),
    "Level 2": (3, 5),
    "Level 3": (3, 5),
}

ZOMBIE_MIX = {
    "Level 1": {"regular": 1},
    "Level 2": {"regular": 5, "axe": 5},
    "Level 3": {"regular": 4, "axe": 4, "molotov": 2},
}

ZOMBIE_SPEEDS = {
    "Level 1": 60,
    "Level 2": 75,
    "Level 3": 80,
}

DOORS = {
    "Level 1": (196, 452, 708, 964),
}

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
GREEN = (64, 112, 58)
BLACK = (12, 6, 12)

BUTTON_WIDTH = 240
BUTTON_HEIGHT = 100
BUTTON_GAP = 24
MENU_TOP = 240

BUTTON_COLOR = PLUM
BUTTON_HOVER_COLOR = RED
BORDER_WIDTH = 2
BORDER_COLOR = ORANGE
BORDER_HOVER_COLOR = GOLD
TEXT_COLOR = CREAM
TEXT_HOVER_COLOR = "white"

MUSIC_ON_COLOR = ORANGE
MUSIC_ON_HOVER_COLOR = GOLD
MUSIC_OFF_COLOR = PLUM
MUSIC_OFF_HOVER_COLOR = RED
MUSIC_RADIUS = 44

LEVEL_MUSIC_VOLUME = 0.6
LOW_HP_MUSIC_VOLUME = 0.25
SOUND_CHANNELS = 32

FLOOR = Rect((66, 170), (1150, 484))
WALK_AREA = FLOOR.inflate(-32, 0)
LEVEL_START = (280, 430)
MAX_FRAME_TIME = 0.05
SCREEN_EDGE = 48
WAVE_PAUSE = 3
ZOMBIE_PAUSE = (0.5, 2)
SPAWN_DISTANCE = 300
DOOR_Y = 160
DOOR_TIME = 0.6

FRAME_COUNT = 4
IDLE_FPS = 4
WALK_FPS = 8

LEON_SPEED = 200
FIRE_DELAY = 0.4
MAGAZINE_SIZE = 8
RELOAD_TIME = 1.8

MAX_HP = 100
LOW_HP = 40
LOW_HP_WALK = 0.65
LOW_HP_FIRE_DELAY = 1.6
LOW_HP_ZOMBIES = 0.6

QTE_KEYS = (
    keys.Q, keys.E, keys.F, keys.G, keys.T, keys.Z, keys.X, keys.C, keys.V
)
QTE_TIME = 2
SAFE_TIME = 1.5
HOLD_GAP = 26
HOLD_LIFT = 18
LEON_HITBOX = (14, 4, 54)

BULLET_IMAGE = "projectiles/bullet/projectile_bullet"
BULLET_SPEED = 900
MUZZLE_X = 24
MUZZLE_Y = 36

ASHLEY_DELAY = 0.75
ASHLEY_REACTION = 0.3
ASHLEY_GAP = 60
ASHLEY_SPEED = LEON_SPEED * 1.3
ASHLEY_MIN_DISTANCE = min(28, ASHLEY_GAP / 2)
ASHLEY_STOP_TIME = 0.1
CLEAR_ABOVE = 46
CLEAR_BELOW = 34
ASHLEY_HITBOX = (12, 12, 50)

ZOMBIE_HITBOX = (18, 2, 62)
ZOMBIE_HP = 3
ZOMBIE_SPACING = 56
HEADSHOT_CHANCE = 0.1
KNOCKBACK = 6
STUMBLE_BULLETS = (1, 4)
STUMBLE_TIME = 0.7
STUN_TIME = 1.2
SHOVE_DISTANCE = 90

GRAB_DAMAGE = (35, 50)
GRAB_REACH = (36, 26)
LUNGE_RANGE = 180
LUNGE_PATIENCE = (0, 1)
LUNGE_WARNING = 0.5
LUNGE_SPEED = 520
LUNGE_TIME = 0.5
LUNGE_REST = 1
CARRY_SPEED = 180
CARRY_DISTANCE = 450

THROW_HAND = (20, 40)
THROW_WARNING = 0.7
THROW_PATIENCE = 1
THROW_FINISH = 0.3
REARM_TIME = 0.5
PROJECTILE_FPS = 14

AXE_DAMAGE = 20
AXE_SPEED = 600
AXE_SIZE = 16
AXE_RANGE = (120, 540)
AXE_RISKY_RANGE = 380
AXE_PAUSE = (3, 5)
AXE_SPACE = 20
SWING_REACH = (64, 30)
SWING_DISTANCE = 44
SWING_FRAMES = (1, 1, 1, 2, 3, 4, 5, 6, 7)
SWING_TIME = 0.9
SWING_HIT = 0.4
SWING_REST = 1

MOLOTOV_RANGE = (0, 520)
MOLOTOV_PAUSE = (8, 12)
MOLOTOV_DISTANCE = 260
BOTTLE_TIME = 1.2
BOTTLE_HEIGHT = 130

FIRE_TIME = 4
FIRE_SIZE = (27, 16)
FIRE_DAMAGE = 5
FIRE_TICK = 0.5
FIRE_FPS = 10
FLAMES = ((-15, -7), (15, -7), (0, 0), (-10, 7), (11, 7))
ASHLEY_BURN_TIME = 0.5
PANIC_TIME = 2

FALL_TIME = 0.3
BODY_TIME = 1.5
DEATH_PAUSE = 3


def menu_button(row):
    x = (WIDTH - BUTTON_WIDTH) // 2
    y = MENU_TOP + row * (BUTTON_HEIGHT + BUTTON_GAP)
    return Rect((x, y), (BUTTON_WIDTH, BUTTON_HEIGHT))


play_button = menu_button(0)
controls_button = menu_button(1)
exit_button = menu_button(2)
back_button = Rect(
    (40, HEIGHT - BUTTON_HEIGHT - 20),
    (BUTTON_WIDTH - 40, BUTTON_HEIGHT),
)

MUSIC_POS = (WIDTH // 2, exit_button.bottom + BUTTON_GAP + MUSIC_RADIUS)

AMMO_PANEL = Rect((20, HEIGHT - 56), (MAGAZINE_SIZE * 20 + 24, 44))
HP_PANEL = Rect((AMMO_PANEL.right + 20, HEIGHT - 56), (260, 44))

window = "Menu"
music_track = WINDOW_MUSIC[window]
enable_music = True
mouse_pos = (0, 0)
hovered_button = None

pygame.mixer.set_num_channels(SOUND_CHANNELS)

leon = None
ashley = None
waves = None
zombies = []
bullets = []
axes = []
bottles = []
fires = []
lost = False


def clamp(value, low, high):
    return min(max(value, low), high)


class Character(Actor):
    def __init__(self, name, pos, hitbox=None):
        super().__init__(f"{name}_idle_right_1", pos, ("center", "bottom"))
        self.name = name
        self.hitbox = hitbox
        self.facing = 1
        self.action = "idle"
        self.action_time = 0
        self.alive = True
        self.captor = None
        self.safe_time = 0
        self.burn_wait = 0

    def show(self, action, frame):
        side = "right" if self.facing > 0 else "left"
        self.image = f"{self.name}_{action}_{side}_{frame}"

    def animate(self, action, dt):
        if action == self.action:
            self.action_time += dt
        else:
            self.action = action
            self.action_time = 0

        fps = WALK_FPS if action == "walk" else IDLE_FPS
        self.show(action, int(self.action_time * fps) % FRAME_COUNT + 1)

    def look(self, dx, minimum):
        if abs(dx) > minimum:
            self.facing = 1 if dx > 0 else -1

    def move_toward(self, x, y, speed, dt):
        distance = math.hypot(x - self.x, y - self.y)
        step = speed * dt
        if distance <= step:
            self.pos = (x, y)
            return True
        self.x += (x - self.x) * step / distance
        self.y += (y - self.y) * step / distance
        return False

    def can_be_grabbed(self):
        return not self.captor and self.safe_time == 0

    def is_hit_by(self, bullet):
        side, bottom, top = self.hitbox
        left, right = sorted((bullet.old_x, bullet.x))
        in_reach = left - side < self.x < right + side
        return in_reach and bottom < self.y - bullet.y < top

    def body(self):
        side, bottom, top = self.hitbox
        return Rect((self.x - side, self.y - top), (2 * side, top - bottom))

    def burn(self, in_fire, dt):
        self.burn_wait = max(0, self.burn_wait - dt)
        if in_fire and self.burn_wait == 0:
            self.burn_wait = FIRE_TICK
            self.get_burned()

    def fall(self, direction):
        self.alive = False
        animate(self, duration=FALL_TIME, angle=-90 * direction)

    def depth(self):
        return self.captor.y + 1 if self.captor else self.y


class Leon(Character):
    def __init__(self, pos):
        super().__init__("leon/hero", pos, LEON_HITBOX)
        self.hp = MAX_HP
        self.ammo = MAGAZINE_SIZE
        self.fire_wait = 0
        self.reload_left = 0
        self.vertical = 0
        self.qte_key = None
        self.qte_left = 0

    def is_low(self):
        return self.hp < LOW_HP

    def update(self, dt):
        self.safe_time = max(0, self.safe_time - dt)
        self.fire_wait = max(0, self.fire_wait - dt)
        if self.captor:
            self.struggle(dt)
        elif self.reload_left > 0:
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

        speed = LEON_SPEED * (LOW_HP_WALK if self.is_low() else 1)
        step = speed * dt / math.hypot(dx, dy)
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
        if self.is_low():
            self.fire_wait *= LOW_HP_FIRE_DELAY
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

    def get_grabbed(self, zombie):
        self.captor = zombie
        self.facing = -zombie.facing
        self.vertical = 0
        self.reload_left = 0
        self.qte_key = random.choice(QTE_KEYS)
        self.qte_left = QTE_TIME
        sounds.leon.gun_reload.stop()
        self.lose_hp(random.randint(*GRAB_DAMAGE), zombie.facing)

    def get_cut(self, direction):
        sounds.projectiles.axe.impact.play()
        self.lose_hp(AXE_DAMAGE, direction)

    def get_burned(self):
        self.lose_hp(FIRE_DAMAGE, -self.facing)

    def lose_hp(self, damage, direction):
        self.hp = max(0, self.hp - damage)
        if sounds.leon.damage.get_num_channels() == 0:
            sounds.leon.damage.play()
        if self.hp == 0:
            self.die(direction)
        elif self.is_low():
            start_low_hp()

    def struggle(self, dt):
        self.animate("idle", dt)
        self.qte_left = max(0, self.qte_left - dt)
        if self.qte_left == 0:
            self.die(self.captor.facing)

    def break_free(self):
        zombie = self.captor
        self.get_released()
        zombie.get_shoved()

    def get_released(self):
        self.captor = None
        self.safe_time = SAFE_TIME

    def die(self, direction):
        self.captor = None
        self.fall(direction)
        lose(sounds.leon.death)

    def draw(self):
        x, y = self.pos
        if self.captor:
            self.pos = (x + random.choice((-2, 0, 2)), y - HOLD_LIFT)
        super().draw()
        self.pos = (x, y)


class Ashley(Character):
    def __init__(self, pos):
        super().__init__("ashley/ashley", pos, ASHLEY_HITBOX)
        self.time = 0
        self.trail = deque()
        self.footstep = leon.pos
        self.waiting = True
        self.dodging = False
        self.notice_time = 0
        self.burn_time = 0
        self.still_time = ASHLEY_STOP_TIME

    def update(self, dt):
        self.safe_time = max(0, self.safe_time - dt)
        if self.captor:
            return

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
            self.look(leon.x - self.x, 6)
            self.animate("idle", dt)
        else:
            self.look(self.x - old_x, abs(self.y - old_y) / 2)
            self.animate("walk", dt)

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
        return (self.x - leon.x) * leon.facing > 2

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
            self.wait_for_leon()

    def wait_for_leon(self):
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

    def get_grabbed(self, zombie):
        self.captor = zombie
        self.ride()
        sounds.ashley.ashley_kidnap.play()

    def ride(self):
        zombie = self.captor
        self.facing = zombie.facing
        self.show("idle", 1)
        self.angle = 90 * zombie.facing
        self.pos = (zombie.x + 40 * zombie.facing, zombie.y - 36)

    def get_released(self):
        x = clamp(self.captor.x, WALK_AREA.left, WALK_AREA.right)
        y = clamp(self.captor.y, WALK_AREA.top, WALK_AREA.bottom)
        self.captor = None
        self.safe_time = SAFE_TIME
        self.notice_time = 0
        self.angle = 0
        self.pos = (x, y)
        self.wait_for_leon()

    def burn(self, in_fire, dt):
        if in_fire and not self.captor:
            self.burn_time += dt
        else:
            self.burn_time = 0
        if self.burn_time >= ASHLEY_BURN_TIME:
            self.die(-self.facing)

    def get_cut(self, direction):
        sounds.projectiles.axe.impact.play()
        self.die(direction)

    def get_shot(self, direction):
        self.die(direction)

    def die(self, direction):
        self.fall(direction)
        lose(sounds.ashley.ashley_kidnap)


class Zombie(Character):
    def __init__(self, kind, pos):
        super().__init__(f"zombie/zombie_{kind}", pos, ZOMBIE_HITBOX)
        self.speed = ZOMBIE_SPEEDS[window]
        self.hp = ZOMBIE_HP
        self.stumble_in = random.randint(*STUMBLE_BULLETS)
        self.door = self.x
        self.state = self.rest
        self.time_left = DOOR_TIME if self.is_in_door() else 0

    def is_in_door(self):
        return self.y < WALK_AREA.top

    def enter(self, state, duration=0):
        self.state = state
        self.time_left = duration
        self.angle = 0

    def update(self, dt):
        self.time_left -= dt
        self.state(dt)

    def play(self, action, frames, duration):
        progress = 1 - max(0, self.time_left) / duration
        index = min(int(progress * len(frames)), len(frames) - 1)
        self.show(action, frames[index])

    def rest(self, dt):
        self.animate("idle", dt)
        if self.time_left <= 0:
            self.enter(self.walk)

    def walk_toward(self, x, y, dt):
        self.move_toward(x, y, self.speed, dt)
        if not self.is_in_door():
            self.keep_apart(dt)
        self.animate("walk", dt)

    def keep_apart(self, dt):
        push = self.speed * dt / 2
        for other in zombies:
            if other is self or not other.alive:
                continue
            if math.dist(self.pos, other.pos) < ZOMBIE_SPACING:
                self.y += push if self.y > other.y else -push
        self.y = clamp(self.y, WALK_AREA.top, WALK_AREA.bottom)

    def stumble(self, dt):
        self.show("idle", 1)
        self.angle = 15 * self.facing
        if self.time_left <= 0:
            self.enter(self.rest)

    def get_shot(self, direction):
        is_headshot = random.random() < HEADSHOT_CHANCE
        self.lose_hp(self.hp if is_headshot else 1, direction)
        if not self.alive:
            return

        self.x += KNOCKBACK * direction
        self.stumble_in -= 1
        if self.stumble_in == 0:
            self.stumble_in = random.randint(*STUMBLE_BULLETS)
            if leon.captor is not self:
                self.enter(self.stumble, STUMBLE_TIME)

    def get_burned(self):
        self.lose_hp(1, -self.facing)

    def lose_hp(self, damage, direction):
        sounds.zombie.damaged.play()
        self.hp -= damage
        if self.hp <= 0:
            self.die(direction)

    def die(self, direction):
        for victim in (leon, ashley):
            if victim.captor is self:
                victim.get_released()
        self.enter(self.lie_dead, BODY_TIME)
        self.fall(direction)

    def lie_dead(self, dt):
        pass


class RegularZombie(Zombie):
    def __init__(self, pos):
        super().__init__("regular", pos)
        self.patience = 0
        self.victim = None
        self.direction = (0, 0)

    def rest(self, dt):
        super().rest(dt)
        self.patience = random.uniform(*LUNGE_PATIENCE)

    def walk(self, dt):
        target = self.nearest_victim()
        distance = math.dist(self.pos, target.pos)
        self.look(target.x - self.x, 4)

        if target.can_be_grabbed() and distance < LUNGE_RANGE:
            self.patience -= dt
            if self.patience <= 0:
                self.victim = target
                self.enter(self.prepare, LUNGE_WARNING)
                return

        if distance < ZOMBIE_SPACING:
            self.animate("idle", dt)
        else:
            self.walk_toward(target.x, target.y, dt)

    def nearest_victim(self):
        victims = [v for v in (leon, ashley) if not v.captor]
        return min(
            victims or [leon], key=lambda v: math.dist(self.pos, v.pos)
        )

    def prepare(self, dt):
        self.look(self.victim.x - self.x, 4)
        self.show("grab", 1)
        if self.victim.captor:
            self.enter(self.rest)
        elif self.time_left <= 0:
            dx = self.victim.x - self.x
            dy = self.victim.y - self.y
            distance = math.hypot(dx, dy) or 1
            self.direction = (dx / distance, dy / distance)
            self.enter(self.lunge, LUNGE_TIME)

    def lunge(self, dt):
        dx, dy = self.direction
        step = LUNGE_SPEED * dt
        x = self.x + dx * step
        y = self.y + dy * step
        if WALK_AREA.left <= self.x <= WALK_AREA.right:
            x = clamp(x, WALK_AREA.left, WALK_AREA.right)
        self.x = x
        self.y = clamp(y, WALK_AREA.top, WALK_AREA.bottom)
        self.show("grab", 2)

        if self.can_reach(leon):
            self.pos = (leon.x - self.facing * HOLD_GAP, leon.y)
            self.enter(self.hold)
            leon.get_grabbed(self)
        elif self.can_reach(ashley):
            self.facing = self.way_out()
            self.enter(self.carry)
            ashley.get_grabbed(self)
        elif self.time_left <= 0:
            self.enter(self.rest, LUNGE_REST)

    def can_reach(self, victim):
        reach_x, reach_y = GRAB_REACH
        return (
            victim.can_be_grabbed()
            and abs(victim.x - self.x) < reach_x
            and abs(victim.y - self.y) < reach_y
        )

    def hold(self, dt):
        self.show("grab", 5 + int(-self.time_left * WALK_FPS) % 2)

    def way_out(self):
        nearest = -1 if self.x < WIDTH / 2 else 1
        distance = self.x if nearest < 0 else WIDTH - self.x
        return nearest if distance > CARRY_DISTANCE else -nearest

    def carry(self, dt):
        self.x += self.facing * CARRY_SPEED * dt
        self.animate("walk", dt * 2)
        ashley.ride()
        if not -SCREEN_EDGE < self.x < WIDTH + SCREEN_EDGE:
            lose(sounds.ashley.ashley_death)

    def stumble(self, dt):
        super().stumble(dt)
        if self.time_left <= 0 and ashley.captor is self:
            self.enter(self.carry)

    def get_shoved(self):
        x = self.x - self.facing * SHOVE_DISTANCE
        x = clamp(x, WALK_AREA.left, WALK_AREA.right)
        animate(self, duration=0.2, tween="decelerate", x=x)
        self.enter(self.stumble, STUN_TIME)


class ThrowingZombie(Zombie):
    def __init__(self, kind, pos, throw_range, throw_pause):
        super().__init__(kind, pos)
        self.throw_range = throw_range
        self.throw_pause = throw_pause
        self.throw_wait = random.uniform(0, throw_pause[0] / 2)

    def update(self, dt):
        self.throw_wait -= dt
        super().update(dt)

    def can_throw(self):
        nearest, farthest = self.throw_range
        return (
            self.throw_wait <= 0
            and not leon.captor
            and WALK_AREA.collidepoint(self.pos)
            and nearest < math.dist(self.pos, leon.pos) < farthest
        )

    def has_clear_shot(self):
        return True

    def hand(self):
        x, y = THROW_HAND
        return self.x + x * self.facing, self.y - y

    def aim(self, dt):
        self.look(leon.x - self.x, 4)
        self.play("throw", (1, 2), THROW_WARNING)
        if self.time_left <= 0 and self.has_clear_shot():
            self.throw()
            self.throw_wait = random.uniform(*self.throw_pause)
            self.enter(self.finish_throw, THROW_FINISH)
        elif self.time_left <= -THROW_PATIENCE:
            self.throw_wait = THROW_PATIENCE
            self.enter(self.walk)

    def finish_throw(self, dt):
        self.play("throw", (3, 4, 5), THROW_FINISH)
        if self.time_left <= 0:
            self.enter(self.rearm, REARM_TIME)

    def rearm(self, dt):
        self.play("reload", (1, 2, 3), REARM_TIME)
        if self.time_left <= 0:
            self.enter(self.walk)


class AxeZombie(ThrowingZombie):
    def __init__(self, pos):
        super().__init__("axe", pos, AXE_RANGE, AXE_PAUSE)
        self.has_swung = False

    def walk(self, dt):
        self.look(leon.x - self.x, 4)
        beside_leon = (leon.x - self.facing * SWING_DISTANCE, leon.y)
        if self.can_swing():
            self.has_swung = False
            self.enter(self.swing, SWING_TIME)
        elif self.can_throw() and self.has_clear_shot():
            sounds.zombie.axe_throw.play()
            self.enter(self.aim, THROW_WARNING)
        elif math.dist(self.pos, beside_leon) > 4:
            self.walk_toward(*beside_leon, dt)
        else:
            self.animate("idle", dt)

    def can_swing(self):
        reach_x, reach_y = SWING_REACH
        return (
            not leon.captor
            and abs(leon.x - self.x) < reach_x
            and abs(leon.y - self.y) < reach_y
        )

    def has_clear_shot(self):
        is_far = math.dist(self.pos, leon.pos) > AXE_RISKY_RANGE
        if is_far and ashley.trail and not ashley.captor:
            return False

        start_x, start_y = self.hand()
        x, y = leon.body().center
        behind_leon = (2 * x - start_x, 2 * y - start_y)
        space = ashley.body().inflate(AXE_SPACE, AXE_SPACE)
        return not space.clipline((start_x, start_y), behind_leon)

    def throw(self):
        axes.append(Axe(self.hand(), leon.body().center, self.facing))

    def swing(self, dt):
        self.play("melee", SWING_FRAMES, SWING_TIME)
        if not self.has_swung and self.time_left <= SWING_HIT:
            self.has_swung = True
            if self.can_swing() and (leon.x - self.x) * self.facing > -10:
                leon.get_cut(self.facing)
        if self.time_left <= 0:
            self.enter(self.rest, SWING_REST)


class MolotovZombie(ThrowingZombie):
    def __init__(self, pos):
        super().__init__("molotov", pos, MOLOTOV_RANGE, MOLOTOV_PAUSE)

    def walk(self, dt):
        self.look(leon.x - self.x, 4)
        if self.can_throw():
            self.enter(self.aim, THROW_WARNING)
        elif math.dist(self.pos, leon.pos) > MOLOTOV_DISTANCE:
            self.walk_toward(leon.x, leon.y, dt)
        else:
            self.animate("idle", dt)

    def throw(self):
        bottles.append(Bottle(self.hand(), leon.pos))

    def get_shot(self, direction):
        has_bottle_up = self.state == self.aim
        super().get_shot(direction)
        if has_bottle_up:
            fires.append(Fire(self.pos))
            self.show("throw", 5)
            if self.alive:
                self.enter(self.panic, PANIC_TIME)

    def panic(self, dt):
        self.show("throw", 5)
        self.angle = 15 if int(self.time_left * WALK_FPS) % 2 else -15
        if self.time_left <= 0:
            self.enter(self.rearm, REARM_TIME)


ZOMBIE_KINDS = {
    "regular": RegularZombie,
    "axe": AxeZombie,
    "molotov": MolotovZombie,
}


class Axe(Actor):
    def __init__(self, pos, target, facing):
        self.side = "right" if facing > 0 else "left"
        super().__init__(f"projectiles/axe/projectile_axe_{self.side}_1", pos)
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.hypot(dx, dy) or 1
        self.speed = (dx / distance * AXE_SPEED, dy / distance * AXE_SPEED)
        self.facing = facing
        self.time = 0
        self.spent = False

    def update(self, dt):
        old_pos = self.pos
        self.x += self.speed[0] * dt
        self.y += self.speed[1] * dt
        self.time += dt
        frame = int(self.time * PROJECTILE_FPS) % 8 + 1
        self.image = f"projectiles/axe/projectile_axe_{self.side}_{frame}"

        if not (-40 < self.x < WIDTH + 40 and -40 < self.y < HEIGHT + 40):
            self.spent = True

        path = (old_pos, self.pos)
        if leon.body().inflate(AXE_SIZE, AXE_SIZE).clipline(path):
            self.spent = True
            leon.get_cut(self.facing)
        elif not ashley.captor and ashley.body().clipline(path):
            self.spent = True
            ashley.get_cut(self.facing)

    def depth(self):
        return self.y + 30


class Bottle(Actor):
    def __init__(self, pos, target):
        super().__init__("projectiles/molotov/projectile_bottle_1", pos)
        self.start = pos
        self.target = target
        self.ground_y = target[1]
        self.time = 0
        self.spent = False

    def update(self, dt):
        self.time += dt
        progress = min(1, self.time / BOTTLE_TIME)
        start_x, start_y = self.start
        x, y = self.target
        arc = 4 * BOTTLE_HEIGHT * progress * (1 - progress)
        self.pos = (
            start_x + (x - start_x) * progress,
            start_y + (y - start_y) * progress - arc,
        )
        frame = int(self.time * PROJECTILE_FPS) % 8 + 1
        self.image = f"projectiles/molotov/projectile_bottle_{frame}"
        if progress == 1:
            self.spent = True
            fires.append(Fire(self.target))

    def depth(self):
        return self.ground_y

    def draw_shadow(self):
        size = 0.4 + 0.6 * min(1, self.time / BOTTLE_TIME)
        width, height = (round(2 * side * size) for side in FIRE_SIZE)
        shadow = Rect((0, 0), (width, height))
        shadow.center = self.target
        pygame.draw.ellipse(screen.surface, BLACK, shadow)
        pygame.draw.ellipse(screen.surface, ORANGE, shadow, BORDER_WIDTH)


class Flame(Actor):
    def __init__(self, pos, delay):
        super().__init__(
            "projectiles/molotov/fx_fire_1", pos, ("center", "bottom")
        )
        self.delay = delay

    def burn(self, time):
        frames = (2, 3, 4, 3)
        frame = frames[int(time * FIRE_FPS + self.delay) % len(frames)]
        if time < 0.1 or time > FIRE_TIME - 0.1:
            frame = 1
        elif time > FIRE_TIME - 0.4:
            frame = 5
        self.image = f"projectiles/molotov/fx_fire_{frame}"

    def depth(self):
        return self.y


class Fire:
    def __init__(self, pos):
        self.pos = pos
        self.time = 0
        self.spent = False
        x, y = pos
        self.flames = [
            Flame((x + dx, y + dy + 4), i) for i, (dx, dy) in enumerate(FLAMES)
        ]
        sounds.projectiles.molotov.impact.play()

    def update(self, dt):
        self.time += dt
        self.spent = self.time >= FIRE_TIME
        for flame in self.flames:
            flame.burn(self.time)

    def touches(self, character):
        width, height = FIRE_SIZE
        dx = (character.x - self.pos[0]) / width
        dy = (character.y - self.pos[1]) / height
        return dx * dx + dy * dy < 1


class Bullet(Actor):
    def __init__(self, pos, facing):
        super().__init__(BULLET_IMAGE, pos)
        self.facing = facing
        self.old_x = self.x
        self.spent = False

    def update(self, dt):
        self.old_x = self.x
        self.x += self.facing * BULLET_SPEED * dt
        if not 0 < self.x < WIDTH:
            self.spent = True

        targets = [zombie for zombie in zombies if zombie.alive]
        if not ashley.captor:
            targets.append(ashley)
        hit = [target for target in targets if target.is_hit_by(self)]
        if hit:
            self.spent = True
            first = min(hit, key=lambda target: abs(target.x - self.old_x))
            first.get_shot(self.facing)


class Waves:
    def __init__(self):
        self.left = random.randint(*LEVEL_WAVES[window])
        self.zombies_left = 0
        self.pause = 0
        self.finished = False

    def update(self, dt):
        self.pause -= dt
        if self.pause > 0 or self.finished:
            return

        crowd = LOW_HP_ZOMBIES if leon.is_low() else 1
        if self.zombies_left > 0:
            self.zombies_left -= 1
            self.pause = random.uniform(*ZOMBIE_PAUSE) / crowd
            send_zombie()
        elif any(zombie.alive for zombie in zombies):
            return
        elif self.left > 0:
            self.left -= 1
            size = random.randint(*WAVE_ZOMBIES[window])
            self.zombies_left = max(1, round(size * crowd))
            self.pause = WAVE_PAUSE
        else:
            self.finished = True
            finish_level()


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
    set_music_volume()
    if enable_music:
        get_music().play(-1)


def set_music_volume():
    volume = 1
    if window in LEVELS:
        volume = LEVEL_MUSIC_VOLUME
        if leon.is_low():
            volume = LOW_HP_MUSIC_VOLUME
    get_music().set_volume(volume)


def stop_music():
    get_music().stop()


def stop_sounds():
    for sound in (
        sounds.leon.gun_reload,
        sounds.leon.low_hp,
        sounds.leon.death,
        sounds.ashley.ashley_kidnap,
        sounds.ashley.ashley_death,
        sounds.zombie.axe_throw,
        sounds.projectiles.molotov.impact,
        sounds.misc.advance,
        sounds.misc.victory,
    ):
        sound.stop()


def start_low_hp():
    set_music_volume()
    if sounds.leon.low_hp.get_num_channels() == 0:
        sounds.leon.low_hp.play(-1)


def start_level():
    global leon, ashley, waves, lost

    x, y = LEVEL_START
    leon = Leon((x, y))
    ashley = Ashley((x - ASHLEY_GAP, y))
    waves = Waves()
    for group in (zombies, bullets, axes, bottles, fires):
        group.clear()
    lost = False


def restart_game():
    change_window(LEVELS[0])


def clear_projectiles():
    for group in (bullets, axes, bottles):
        group.clear()


def lose(sound):
    global lost

    if lost:
        return
    lost = True
    clock.unschedule(next_level)
    clear_projectiles()
    stop_sounds()
    stop_music()
    sound.play()
    pause = max(DEATH_PAUSE, sound.get_length())
    clock.schedule_unique(restart_game, pause)


def finish_level():
    clear_projectiles()
    fires.clear()
    stop_sounds()
    stop_music()
    is_last = window == LEVELS[-1]
    sound = sounds.misc.victory if is_last else sounds.misc.advance
    sound.play()
    clock.schedule_unique(next_level, sound.get_length())


def next_level():
    number = LEVELS.index(window) + 1
    change_window(LEVELS[number] if number < len(LEVELS) else "Menu")


def send_zombie():
    spots = [(x, DOOR_Y) for x in DOORS.get(window, ())]
    for x in (-SCREEN_EDGE, WIDTH + SCREEN_EDGE):
        y = random.randint(WALK_AREA.top, WALK_AREA.bottom)
        spots.append((x, y))

    far_spots = [
        spot for spot in spots
        if math.dist(spot, leon.pos) > SPAWN_DISTANCE
        and math.dist(spot, ashley.pos) > SPAWN_DISTANCE
    ]
    mix = ZOMBIE_MIX[window]
    kind = random.choices(list(mix), list(mix.values()))[0]
    zombies.append(ZOMBIE_KINDS[kind](random.choice(far_spots or spots)))


def change_window(new_window):
    global window, music_track

    window = new_window
    set_hovered_button(button_at(mouse_pos))
    clock.unschedule(restart_game)
    clock.unschedule(next_level)
    stop_sounds()
    if window in LEVELS:
        start_level()

    new_track = WINDOW_MUSIC[new_window]
    if new_track != music_track or get_music().get_num_channels() == 0:
        stop_music()
        music_track = new_track
        play_music()
    set_music_volume()


def exit_game():
    quit()


def draw_box(rect, fill, border):
    inside = rect.inflate(-2 * BORDER_WIDTH, -2 * BORDER_WIDTH)
    screen.draw.filled_rect(rect, border)
    screen.draw.filled_rect(inside, fill)


def draw_button(rect, label, name):
    if hovered_button == name:
        fill = BUTTON_HOVER_COLOR
        border = BORDER_HOVER_COLOR
        text = TEXT_HOVER_COLOR
    else:
        fill = BUTTON_COLOR
        border = BORDER_COLOR
        text = TEXT_COLOR

    draw_box(rect, fill, border)
    screen.draw.text(label, center=rect.center, fontsize=56, color=text)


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

    screen.draw.filled_circle(MUSIC_POS, MUSIC_RADIUS, border)
    screen.draw.filled_circle(MUSIC_POS, MUSIC_RADIUS - BORDER_WIDTH, fill)

    screen.draw.filled_circle((x - 14, y + 16), 8, note)
    screen.draw.filled_circle((x + 12, y + 16), 8, note)
    screen.draw.filled_rect(Rect((x - 10, y - 20), (4, 36)), note)
    screen.draw.filled_rect(Rect((x + 16, y - 20), (4, 36)), note)
    screen.draw.filled_rect(Rect((x - 10, y - 20), (30, 8)), note)

    if not enable_music:
        for offset in range(-3, 3):
            start = (x - 28 + offset, y + 28)
            end = (x + 28 + offset, y - 28)
            screen.draw.line(start, end, note)


def draw_menu():
    draw_button(play_button, "Play", "play")
    draw_button(controls_button, "Controls", "controls")
    draw_button(exit_button, "Exit", "exit")
    draw_music_button()


def draw_ammo():
    draw_box(AMMO_PANEL, PLUM, ORANGE)
    if leon.reload_left > 0:
        text = "Reloading"
    elif leon.ammo == 0:
        text = "R to reload"
    else:
        x, y = AMMO_PANEL.topleft
        for i in range(leon.ammo):
            screen.blit(BULLET_IMAGE, (x + 10 + i * 20, y + 10))
        return
    screen.draw.text(text, center=AMMO_PANEL.center, fontsize=40, color=CREAM)


def draw_hp():
    draw_box(HP_PANEL, PLUM, ORANGE)
    bar = HP_PANEL.inflate(-12, -12)
    bar.width = bar.width * leon.hp // MAX_HP
    screen.draw.filled_rect(bar, RED if leon.is_low() else GREEN)
    text = f"HP {leon.hp}"
    screen.draw.text(text, center=HP_PANEL.center, fontsize=36, color=CREAM)


def draw_qte():
    key = Rect((leon.x - 36, leon.y - 170), (72, 72))
    draw_box(key, CREAM, PLUM)
    name = leon.qte_key.name
    screen.draw.text(name, center=key.center, fontsize=64, color=PLUM)

    timer = Rect((key.x, key.bottom + 6), (key.width, 12))
    draw_box(timer, PLUM, PLUM)
    timer.width = round(timer.width * leon.qte_left / QTE_TIME)
    screen.draw.filled_rect(timer, ORANGE)


def draw_open_door(x):
    screen.draw.filled_rect(Rect((x - 28, 80), (58, 76)), BLACK)


def has_won():
    return waves.finished and window == LEVELS[-1]


def draw_win():
    screen.draw.text(
        "You win!",
        center=(WIDTH // 2, HEIGHT // 2 - 40),
        fontsize=160,
        color=GOLD,
        owidth=1,
        ocolor=PLUM,
    )


def draw_level():
    for zombie in zombies:
        if zombie.is_in_door():
            draw_open_door(zombie.door)
    for bottle in bottles:
        bottle.draw_shadow()

    actors = [leon, ashley, *zombies, *axes, *bottles]
    for fire in fires:
        actors += fire.flames
    for actor in sorted(actors, key=lambda actor: actor.depth()):
        actor.draw()
    for bullet in bullets:
        bullet.draw()

    draw_ammo()
    draw_hp()
    if leon.captor:
        draw_qte()
    if has_won():
        draw_win()


def burn_characters(dt):
    for character in (leon, ashley, *zombies):
        if character.alive:
            in_fire = any(fire.touches(character) for fire in fires)
            character.burn(in_fire, dt)


def update(dt):
    if window not in LEVELS:
        return

    dt = min(dt, MAX_FRAME_TIME)
    if lost:
        for character in (leon, ashley, *zombies):
            if character.alive and not character.captor:
                character.animate("idle", dt)
        for fire in fires:
            fire.update(dt)
        return

    waves.update(dt)
    for actor in (leon, ashley, *zombies, *bullets, *axes, *bottles, *fires):
        actor.update(dt)
    burn_characters(dt)

    zombies[:] = [z for z in zombies if z.alive or z.time_left > 0]
    for group in (bullets, axes, bottles, fires):
        group[:] = [item for item in group if not item.spent]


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
    elif window in LEVELS and not lost and not has_won():
        if leon.captor:
            if key == leon.qte_key:
                leon.break_free()
        elif key == keys.SPACE:
            leon.shoot()
        elif key == keys.R:
            leon.reload()


play_music()

pgzrun.go()
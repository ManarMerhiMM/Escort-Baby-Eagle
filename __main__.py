"""
This code file consists of the following
1. Settings: the numbers that control how the game looks and plays (game settings especially can be adjusted for balancing reasons)
2. Helpers: a few drawing functions and the audio
3. Characters: Leon, Ashley, the zombies and Serena
4. Projectiles and hazards: bullets, axes, bottles, acid and fire
5. Waves and scenes: when zombies come, and who says what
6. Windows: the buttons, the menu, the controls and the levels
7. The game, and the functions that Pygame Zero calls

This is how the classes of the characters build on each other:

Character: animations, movement and hitboxes
    Ashley
    Fighter: health
        Leon
        Enemy: one state at a time, such as walking or attacking
            Zombie: what all zombies share
                RegularZombie
                ThrowingZombie: aiming and throwing
                    AxeZombie
                    MolotovZombie
            Serena

Times are in seconds, distances in pixels and speeds in pixels per
second. A pair such as AXE_PAUSE = (3, 5) is a random range.
"""

import math
import random

import pgzrun

# 1. Settings

# The window size and title of the game
WIDTH = 1280
HEIGHT = 720
TITLE = "Escort Baby Eagle"

# The level labels, in the order they are played.
LEVELS = ("Level 1", "Level 2", "Level 3")

# How many waves each level has (ranges to introduce randomness in a Rogue-Like game like this).
LEVEL_WAVES = {
    "Level 1": (3, 4),
    "Level 2": (4, 5),
    "Level 3": (4, 5),
}

# How many zombies come in one wave.
WAVE_ZOMBIES = {
    "Level 1": (2, 4),
    "Level 2": (3, 5),
    "Level 3": (3, 5),
}

# How likely each kind of zombie is: 4, 4 and 2 mean 40%, 40%, 20%.
ZOMBIE_MIX = {
    "Level 1": {"regular": 1},
    "Level 2": {"regular": 5, "axe": 5},
    "Level 3": {"regular": 4, "axe": 4, "molotov": 2},
}

# How fast the zombies walk.
ZOMBIE_SPEEDS = {
    "Level 1": 60,
    "Level 2": 75,
    "Level 3": 80,
}

# The x positions of house doors that zombies can come out of.
DOORS = {
    "Level 1": (196, 452, 708, 964),
}

# Which music and which background belong to which window.
WINDOW_MUSIC = {
    "Menu": "menu_music",
    "Controls": "menu_music",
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

# A Basic Color palette for reusability
PLUM = (48, 16, 40)
RED = (160, 48, 40)
SCARLET = (216, 64, 48)
ORANGE = (240, 136, 48)
GOLD = (248, 208, 104)
CREAM = (240, 200, 160)
GREEN = (64, 112, 58)
BLACK = (12, 6, 12)

# The menu buttons' properties.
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

# The round button that turns the music and all sounds on and off.
SOUND_ON_COLOR = ORANGE
SOUND_ON_HOVER_COLOR = GOLD
SOUND_OFF_COLOR = PLUM
SOUND_OFF_HOVER_COLOR = RED
SOUND_RADIUS = 44

# The music is quieter in levels, and even quieter at low HP.
MENU_MUSIC_VOLUME = 1
LEVEL_MUSIC_VOLUME = 0.6
LOW_HP_MUSIC_VOLUME = 0.25

# Long sounds, which must not play on in the next window.
LONG_SOUNDS = (
    "leon/gun_reload",
    "leon/low_hp",
    "leon/death",
    "ashley/ashley_kidnap",
    "ashley/ashley_death",
    "zombie/axe_throw",
    "projectiles/molotov/impact",
    "projectiles/acid/splash",
    "serena/roar",
    "serena/spit_acid",
    "serena/tecntacle",
    "serena/death",
    "misc/advance",
    "misc/victory",
)

# The floor of the levels. WALK_AREA is the area characters move in.
# Zombies come in from outside, and could run out again with Ashley.
FLOOR = Rect((66, 170), (1150, 484))
WALK_AREA = FLOOR.inflate(-32, 0)
LEVEL_START = (280, 430)

# The longest step the game takes at once, so lag causes no jumps.
MAX_FRAME_TIME = 0.05

# How far outside the screen characters appear and disappear.
SCREEN_EDGE = 48

# The pause before a wave, and between the zombies of a wave.
WAVE_PAUSE = 3
ZOMBIE_PAUSE = (0.5, 2)

# Zombies appear at least this far away, if there is such a spot.
SPAWN_DISTANCE = 300

# Zombies from a house stand in the open door for a moment.
DOOR_Y = 160
DOOR_TIME = 0.6

# Walking and idle animations have four pictures each.
FRAME_COUNT = 4
IDLE_FPS = 4
WALK_FPS = 8

# Leon's walking speed and his gun.
LEON_SPEED = 200
FIRE_DELAY = 0.4
MAGAZINE_SIZE = 8
RELOAD_TIME = 1.8

# Health. Below LOW_HP, Leon walks and fires more slowly, but fewer
# zombies come.
MAX_HP = 100
LOW_HP = 40
LOW_HP_WALK = 0.65
LOW_HP_FIRE_DELAY = 1.6
LOW_HP_ZOMBIES = 0.6

# When Leon is held, one of these keys frees him within QTE_TIME.
QTE_KEYS = (
    keys.Q, keys.E, keys.F, keys.G, keys.T, keys.Z, keys.X, keys.C, keys.V
)
QTE_TIME = 2

# After getting free, nobody can be grabbed again for a moment.
SAFE_TIME = 1.5

# Where Leon hangs while a zombie holds him.
HOLD_GAP = 26
HOLD_LIFT = 18

# Hitboxes are measured from the feet: half the width, the bottom
# edge and the top edge.
LEON_HITBOX = (14, 4, 54)

# Bullets, and where the muzzle is, measured from Leon's feet.
BULLET_IMAGE = "projectiles/bullet/projectile_bullet"
BULLET_SPEED = 900
MUZZLE_X = 24
MUZZLE_Y = 36

# Ashley walks where Leon was ASHLEY_DELAY seconds ago. If he aims at
# her, she needs ASHLEY_REACTION seconds to notice.
ASHLEY_DELAY = 0.75
ASHLEY_REACTION = 0.3
ASHLEY_GAP = 60
ASHLEY_SPEED = LEON_SPEED * 1.3
ASHLEY_MIN_DISTANCE = min(28, ASHLEY_GAP / 2)
ASHLEY_STOP_TIME = 0.1

# This far above or below Leon, she is out of his line of fire.
CLEAR_ABOVE = 46
CLEAR_BELOW = 34
ASHLEY_HITBOX = (12, 12, 50)

# All zombies. They stumble after a random number of bullets.
ZOMBIE_HITBOX = (18, 2, 62)
ZOMBIE_HP = 3
ZOMBIE_SPACING = 56
HEADSHOT_CHANCE = 0.1
KNOCKBACK = 6
STUMBLE_BULLETS = (1, 4)
STUMBLE_TIME = 0.7
STUN_TIME = 1.2
SHOVE_DISTANCE = 90

# Regular zombies lunge, then hold Leon or carry Ashley away.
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

# Axe and molotov zombies both warn, throw and take out a new weapon.
THROW_HAND = (20, 40)
THROW_WARNING = 0.7
THROW_PATIENCE = 1
THROW_FINISH = 0.3
REARM_TIME = 0.5
PROJECTILE_FPS = 14

# Axe zombies. Beyond AXE_RISKY_RANGE they only throw while Leon
# stands still, because Ashley could walk into the axe.
AXE_DAMAGE = 20
AXE_SPEED = 600
AXE_SIZE = 16
AXE_RANGE = (120, 540)
AXE_RISKY_RANGE = 380
AXE_PAUSE = (3, 5)
AXE_SPACE = 20

# The swing of an axe zombie that is close to Leon.
SWING_REACH = (64, 30)
SWING_DISTANCE = 44
SWING_FRAMES = (1, 1, 1, 2, 3, 4, 5, 6, 7)
SWING_TIME = 0.9
SWING_HIT = 0.4
SWING_REST = 1

# Molotov zombies.
MOLOTOV_RANGE = (0, 520)
MOLOTOV_PAUSE = (8, 12)
MOLOTOV_DISTANCE = 260

# How long bottles and acid fly, and how high.
LOB_TIME = 1.2
LOB_HEIGHT = 130

# Fire hurts once per FIRE_TICK. Acid does the same damage.
FIRE_TIME = 4
FIRE_SIZE = (27, 16)
FIRE_DAMAGE = 5
FIRE_TICK = 0.5
FIRE_FPS = 10

# Where the five flames of a fire stand, measured from its center.
FLAMES = ((-15, -7), (15, -7), (0, 0), (-10, 7), (11, 7))

# Ashley dies after this long in the fire without a break.
ASHLEY_BURN_TIME = 0.5

# How long a burning molotov zombie flails around.
PANIC_TIME = 2

# Serena, the final boss.
SERENA_HP = 25
SERENA_SPEED = 110
SERENA_HITBOX = (24, 4, 112)
SERENA_DISTANCE = 200
SERENA_PAUSE = (1, 2)
SERENA_START = 400
SERENA_FALL_TIME = 0.8

# Her acid. The puddles stay until the fight is over.
ACID_HAND = (54, 70)
ACID_WARNING = 0.7
ACID_FINISH = 0.3
ACID_PAUSE = (3, 5)
ACID_CHANCE = 0.6
PUDDLE_SIZE = (44, 16)
SPLASH_FPS = 10
RIPPLE_FPS = 2

# Her tentacles. LASH_REACH says how far they stretch in each of the
# nine pictures of their animation.
LASH_DAMAGE = 25
LASH_RANGE = 360
LASH_WARNING = 0.45
LASH_AIM = 0.25
LASH_SHOULDER = (0, 64)
LASH_ANCHOR = (12, 92)
LASH_REACH = (72, 136, 200, 264, 328, 376, 376, 248, 120)
LASH_WIDTH = 124
LASH_FPS = 10
LASH_TIME = len(LASH_REACH) / LASH_FPS

# What Leon and Ashley say before and after the boss fight.
BOSS_LINES = (
    ("Leon", "ASHLEY, RUN!!!"),
)
ENDING_LINES = (
    ("Ashley", "Leon, My Hero :)"),
    ("Leon", "Told you I'd handle it."),
    ("Ashley", "You should become my bodyguard :)"),
    ("Leon", "You don't need me, let's go home ^ ^"),
)

# How fast text is typed, and the pause before a button press counts.
LETTERS_PER_SECOND = 25
TALK_PAUSE = 0.4

# Serena's roar, and the pause before her first attack.
ROAR_TIME = 1.5
FIGHT_PAUSE = 1.2

# The fall when someone dies, how long zombies' bodies stay, and the
# shortest pause after losing.
FALL_TIME = 0.3
BODY_TIME = 1.5
DEATH_PAUSE = 3

# The panels with the bullets, the health and the conversations.
AMMO_PANEL = Rect((20, HEIGHT - 56), (MAGAZINE_SIZE * 20 + 24, 44))
HP_PANEL = Rect((AMMO_PANEL.right + 20, HEIGHT - 56), (260, 44))
SERENA_PANEL = Rect((WIDTH // 2 - 320, 20), (640, 44))
TALK_PANEL = Rect((WIDTH // 2 - 340, 20), (680, 130))


# 2. Helpers


def clamp(value, low, high):
    """Return the value, limited to the range from low to high."""
    return min(max(value, low), high)


def outside(side):
    """Return an x off the screen, on the right (1) or left (-1)."""
    return WIDTH + SCREEN_EDGE if side > 0 else -SCREEN_EDGE


def draw_box(rect, fill, border):
    """Draw a filled box with a border."""
    inside = rect.inflate(-2 * BORDER_WIDTH, -2 * BORDER_WIDTH)
    screen.draw.filled_rect(rect, border)
    screen.draw.filled_rect(inside, fill)


def draw_ellipse(center, width, height, color):
    """Draw a filled ellipse. The size is measured from its center.

    Pygame Zero can only draw circles, so this draws a line for every
    row of the ellipse.
    """
    x, y = center
    for row in range(-int(height), int(height) + 1):
        half = width * math.sqrt(1 - (row / height) ** 2)
        screen.draw.line((x - half, y + row), (x + half, y + row), color)


class Audio:
    """Plays the music and all sounds, unless they are turned off."""

    def __init__(self):
        self.is_on = True
        self.track = None

    def play(self, name):
        """Play a sound once."""
        if self.is_on:
            sounds.load(name).play()

    def loop(self, name):
        """Repeat a sound until it is stopped."""
        if self.is_on and not self.is_playing(name):
            sounds.load(name).play(-1)

    def stop(self, name):
        """Stop a sound."""
        sounds.load(name).stop()

    def is_playing(self, name):
        """Return True if a sound can be heard right now."""
        return sounds.load(name).get_num_channels() > 0

    def length(self, name):
        """Return how long a sound is."""
        return sounds.load(name).get_length()

    def play_music(self, name, volume):
        """Repeat a music track. If it already plays, it goes on."""
        # Pygame Zero can't play .wav files as music, only as sounds.
        track = "../music/" + name
        if track != self.track:
            self.stop_music()
            self.track = track
        self.set_music_volume(volume)
        self.loop(track)

    def set_music_volume(self, volume):
        """Set the volume of the music, from 0 to 1."""
        sounds.load(self.track).set_volume(volume)

    def stop_music(self):
        """Stop the music."""
        if self.track:
            self.stop(self.track)

    def stop_long_sounds(self):
        """Stop every sound that could play on for a while."""
        for name in LONG_SOUNDS:
            self.stop(name)

    def toggle(self):
        """Turn the music and all sounds on or off."""
        self.is_on = not self.is_on
        if self.is_on:
            self.loop(self.track)
        else:
            self.stop_music()
            self.stop_long_sounds()

# 3. Characters

class Character(Actor):
    """Anyone who walks: Leon, Ashley, the zombies and Serena.

    This class holds what they all share: sprite animations, movement
    and hitboxes. A character belongs to a level and moves in its own
    area. Its position is the point between the feet.
    """

    def __init__(self, level, name, pos, hitbox):
        super().__init__(f"{name}_idle_right_1", pos, ("center", "bottom"))
        self.level = level
        self.area = WALK_AREA
        self.name = name
        self.hitbox = hitbox
        # 1 means right, -1 means left.
        self.facing = 1
        self.action = "idle"
        self.action_time = 0
        self.alive = True
        # The zombie that holds this character, if any.
        self.captor = None
        self.safe_time = 0
        self.burn_wait = 0

    def update(self, dt):
        """Do everything the character does in one frame."""
        raise NotImplementedError

    def get_burned(self):
        """Get hurt by fire or acid."""
        raise NotImplementedError

    def die(self, direction):
        """Die and fall to the right (1) or to the left (-1)."""
        raise NotImplementedError

    def show(self, action, frame):
        """Show one picture of an action, facing the right way."""
        side = "right" if self.facing > 0 else "left"
        self.image = f"{self.name}_{action}_{side}_{frame}"

    def animate(self, action, dt):
        """Play an animation in a loop, such as walk or idle."""
        if action == self.action:
            self.action_time += dt
        else:
            self.action = action
            self.action_time = 0

        fps = WALK_FPS if action == "walk" else IDLE_FPS
        self.show(action, int(self.action_time * fps) % FRAME_COUNT + 1)

    def look(self, dx, minimum):
        """Turn toward dx, unless it is too small to matter."""
        if abs(dx) > minimum:
            self.facing = 1 if dx > 0 else -1

    def move_toward(self, x, y, speed, dt):
        """Take a step toward (x, y). Return True on arrival."""
        distance = math.hypot(x - self.x, y - self.y)
        step = speed * dt
        if distance <= step:
            self.pos = (x, y)
            return True
        self.x += (x - self.x) * step / distance
        self.y += (y - self.y) * step / distance
        return False

    def limit_x(self, x):
        """Return x, or the closest x inside the character's area."""
        return clamp(x, self.area.left, self.area.right)

    def limit_y(self, y):
        """Return y, or the closest y inside the character's area."""
        return clamp(y, self.area.top, self.area.bottom)

    def can_be_grabbed(self):
        """Return True if a zombie may grab this character."""
        return not self.captor and self.safe_time == 0

    def is_hit_by(self, bullet):
        """Return True if the bullet just passed through.

        This checks the whole way since the last frame, so that a fast
        bullet can't jump over anyone.
        """
        side, bottom, top = self.hitbox
        left, right = sorted((bullet.old_x, bullet.x))
        in_reach = left - side < self.x < right + side
        return in_reach and bottom < self.y - bullet.y < top

    def body(self):
        """Return the hitbox as a rectangle on the screen."""
        side, bottom, top = self.hitbox
        return Rect((self.x - side, self.y - top), (2 * side, top - bottom))

    def burn(self, in_fire, dt):
        """Get burned once per FIRE_TICK while in the fire."""
        self.burn_wait = max(0, self.burn_wait - dt)
        if in_fire and self.burn_wait == 0:
            self.burn_wait = FIRE_TICK
            self.get_burned()

    def fall(self, direction, duration=FALL_TIME):
        """Fall to the right (1) or to the left (-1), dead."""
        self.alive = False
        animate(self, duration=duration, angle=-90 * direction)

    def depth(self):
        """Return the y for sorting: lower ones are in front."""
        return self.captor.y + 1 if self.captor else self.y

    def draw_behind(self):
        """Draw something behind everyone. Most have nothing there."""


class Fighter(Character):
    """A character with health: Leon and all enemies."""

    def __init__(self, level, name, pos, hitbox, hp):
        super().__init__(level, name, pos, hitbox)
        self.hp = hp
        self.max_hp = hp

    def lose_hp(self, damage, direction):
        """Lose health, and die if nothing is left."""
        self.hp = max(0, self.hp - damage)
        if self.hp == 0:
            self.die(direction)

    def draw_health(self, panel, color, text):
        """Draw a bar that shows how much health is left."""
        draw_box(panel, PLUM, ORANGE)
        bar = panel.inflate(-12, -12)
        bar.width = int(bar.width * (self.hp / self.max_hp))
        screen.draw.filled_rect(bar, color)
        screen.draw.text(text, center=panel.center, fontsize=36, color=CREAM)


class Leon(Fighter):
    """The player. He walks, shoots, reloads and breaks free."""

    def __init__(self, level, pos):
        super().__init__(level, "leon/hero", pos, LEON_HITBOX, MAX_HP)
        self.ammo = MAGAZINE_SIZE
        self.fire_wait = 0
        self.reload_left = 0
        self.vertical = 0
        self.qte_key = None
        self.qte_left = 0

    def is_low(self):
        """Return True if Leon is badly hurt."""
        return self.hp < LOW_HP

    def update(self, dt):
        """Struggle, reload or walk: Leon can only do one."""
        self.safe_time = max(0, self.safe_time - dt)
        self.fire_wait = max(0, self.fire_wait - dt)
        if self.captor:
            self.struggle(dt)
        elif self.reload_left > 0:
            self.continue_reload(dt)
        else:
            self.walk(dt)

    def press_key(self, key):
        """Break free while held, or else shoot and reload."""
        if self.captor:
            if key == self.qte_key:
                self.break_free()
        elif key == keys.SPACE:
            self.shoot()
        elif key == keys.R:
            self.reload()

    def walk(self, dt):
        """Walk with W, A, S and D."""
        dx = keyboard.d - keyboard.a
        dy = keyboard.s - keyboard.w
        self.vertical = dy
        if not dx and not dy:
            self.animate("idle", dt)
            return

        speed = LEON_SPEED * (LOW_HP_WALK if self.is_low() else 1)
        # Diagonal steps must not be longer than straight ones.
        step = speed * dt / math.hypot(dx, dy)
        self.x = self.limit_x(self.x + dx * step)
        self.y = self.limit_y(self.y + dy * step)
        if dx:
            self.facing = dx
        self.animate("walk", dt)

    def shoot(self):
        """Fire one bullet if the gun is loaded and ready."""
        if self.reload_left > 0 or self.fire_wait > 0:
            return
        if self.ammo == 0:
            audio.play("leon/gun_empty")
            return

        self.ammo -= 1
        self.fire_wait = FIRE_DELAY
        if self.is_low():
            self.fire_wait *= LOW_HP_FIRE_DELAY
        muzzle = (self.x + self.facing * MUZZLE_X, self.y - MUZZLE_Y)
        self.level.bullets.append(Bullet(self.level, muzzle, self.facing))
        audio.play("leon/gunshot")

    def reload(self):
        """Start reloading. Leon can't do anything meanwhile."""
        if self.reload_left > 0 or self.ammo == MAGAZINE_SIZE:
            return
        self.reload_left = RELOAD_TIME
        audio.play("leon/gun_reload")

    def continue_reload(self, dt):
        """Show the reload animation until it is done."""
        self.reload_left = max(0, self.reload_left - dt)
        if self.reload_left == 0:
            self.ammo = MAGAZINE_SIZE
            self.animate("idle", dt)
            return
        progress = 1 - self.reload_left / RELOAD_TIME
        frame = min(int(progress * FRAME_COUNT) + 1, FRAME_COUNT)
        self.image = f"leon/reload_{frame}"

    def get_grabbed(self, zombie):
        """Get caught and choose the key that frees Leon."""
        self.captor = zombie
        self.facing = -zombie.facing
        self.vertical = 0
        self.reload_left = 0
        self.qte_key = random.choice(QTE_KEYS)
        self.qte_left = QTE_TIME
        audio.stop("leon/gun_reload")
        self.lose_hp(random.randint(*GRAB_DAMAGE), zombie.facing)

    def get_cut(self, direction):
        """Take damage from an axe."""
        audio.play("projectiles/axe/impact")
        self.lose_hp(AXE_DAMAGE, direction)

    def get_lashed(self, direction):
        """Take damage from Serena's tentacles."""
        self.lose_hp(LASH_DAMAGE, direction)

    def get_burned(self):
        """Take damage from fire or acid."""
        self.lose_hp(FIRE_DAMAGE, -self.facing)

    def recover(self):
        """Get full health and bullets for the boss fight."""
        self.hp = self.max_hp
        self.ammo = MAGAZINE_SIZE
        self.reload_left = 0

    def lose_hp(self, damage, direction):
        """Lose health. At low HP, a warning sound starts."""
        # Don't start the sound while it is still playing.
        if not audio.is_playing("leon/damage"):
            audio.play("leon/damage")
        super().lose_hp(damage, direction)
        if self.alive and self.is_low():
            audio.set_music_volume(LOW_HP_MUSIC_VOLUME)
            audio.loop("leon/low_hp")

    def struggle(self, dt):
        """Hang in the grip, and die when the time is up."""
        self.animate("idle", dt)
        self.qte_left = max(0, self.qte_left - dt)
        if self.qte_left == 0:
            self.die(self.captor.facing)

    def break_free(self):
        """Escape with the right key and push the zombie away."""
        zombie = self.captor
        self.get_released()
        zombie.get_shoved()

    def get_released(self):
        """Leave the grip and be safe for a moment."""
        self.captor = None
        self.safe_time = SAFE_TIME

    def die(self, direction):
        """Fall over and lose the game."""
        self.captor = None
        self.fall(direction)
        self.level.lose("leon/death")

    def draw(self):
        """Draw Leon, lifted and shaking while he is held."""
        x, y = self.pos
        if self.captor:
            self.pos = (x + random.choice((-2, 0, 2)), y - HOLD_LIFT)
        super().draw()
        self.pos = (x, y)

    def draw_status(self):
        """Draw the bullets, the health and the key that frees Leon."""
        self.draw_ammo()
        color = RED if self.is_low() else GREEN
        self.draw_health(HP_PANEL, color, f"HP {self.hp}")
        if self.captor:
            self.draw_qte()

    def draw_ammo(self):
        """Draw the bullets that are left, or a hint to reload."""
        draw_box(AMMO_PANEL, PLUM, ORANGE)
        if self.reload_left > 0:
            text = "Reloading"
        elif self.ammo == 0:
            text = "R to reload"
        else:
            x, y = AMMO_PANEL.topleft
            for i in range(self.ammo):
                screen.blit(BULLET_IMAGE, (x + 10 + i * 20, y + 10))
            return
        screen.draw.text(
            text, center=AMMO_PANEL.center, fontsize=40, color=CREAM
        )

    def draw_qte(self):
        """Draw the key that frees Leon, and the time left."""
        key = Rect((self.x - 36, self.y - 170), (72, 72))
        draw_box(key, CREAM, PLUM)
        name = self.qte_key.name
        screen.draw.text(name, center=key.center, fontsize=64, color=PLUM)

        timer = Rect((key.x, key.bottom + 6), (key.width, 12))
        draw_box(timer, PLUM, PLUM)
        timer.width = round(timer.width * self.qte_left / QTE_TIME)
        screen.draw.filled_rect(timer, ORANGE)


class Ashley(Character):
    """Ashley follows Leon and has to stay alive.

    She remembers his path in a trail and walks it a moment later. If he
    aims at her, she notices after a moment and walks behind him.
    """

    def __init__(self, level, pos):
        super().__init__(level, "ashley/ashley", pos, ASHLEY_HITBOX)
        self.leon = level.leon
        self.time = 0
        # Pairs of a time and the place where Leon was at that time.
        self.trail = []
        self.footstep = self.leon.pos
        self.waiting = True
        self.dodging = False
        self.notice_time = 0
        self.burn_time = 0
        self.still_time = ASHLEY_STOP_TIME
        # The place off the screen she runs to, if she has to leave.
        self.exit = None

    def update(self, dt):
        """Follow Leon, clear his line of fire, or run away."""
        self.safe_time = max(0, self.safe_time - dt)
        if self.captor:
            return
        if self.exit:
            self.move_toward(*self.exit, ASHLEY_SPEED, dt)
            self.animate("walk", dt)
            return

        old_x, old_y = self.pos
        new_footstep = self.track_leon(dt)

        # She freezes first and only moves once she has noticed.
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
            self.look(self.leon.x - self.x, 6)
            self.animate("idle", dt)
        else:
            self.look(self.x - old_x, abs(self.y - old_y) / 2)
            self.animate("walk", dt)

    def track_leon(self, dt):
        """Remember Leon's path and find her next footstep.

        Return True if there is a new footstep to walk to.
        """
        self.time += dt
        newest = self.trail[-1][1] if self.trail else self.footstep
        if self.leon.pos != newest:
            self.trail.append((self.time, self.leon.pos))

        new_footstep = False
        # Skip to the last footstep that is old enough.
        while self.trail and self.trail[0][0] <= self.time - ASHLEY_DELAY:
            self.footstep = self.trail.pop(0)[1]
            new_footstep = True
        return new_footstep

    def follow_footsteps(self, new_footstep, dt):
        """Walk to the footstep, but not too close to Leon."""
        distance = math.dist(self.pos, self.leon.pos)
        if distance <= ASHLEY_GAP:
            self.waiting = True
        elif new_footstep or not self.trail:
            # Walk on if that brings her closer to Leon.
            if distance >= math.dist(self.footstep, self.leon.pos):
                self.waiting = False

        if not self.waiting and not self.notice_time:
            self.move_toward(*self.footstep, ASHLEY_SPEED, dt)

    def is_in_front(self):
        """Return True if she is on the side Leon faces."""
        return (self.x - self.leon.x) * self.leon.facing > 2

    def is_in_the_way(self):
        """Return True if she blocks Leon's aim or his way."""
        distance = math.dist(self.pos, self.leon.pos)
        if not self.is_in_front():
            return distance < ASHLEY_MIN_DISTANCE

        above = self.leon.y - CLEAR_ABOVE
        below = self.leon.y + CLEAR_BELOW
        return distance <= ASHLEY_GAP or above < self.y < below

    def clear_row(self):
        """Return a y that is out of Leon's line of fire."""
        above = self.leon.y - CLEAR_ABOVE
        below = self.leon.y + CLEAR_BELOW
        if above < self.area.top:
            return below
        if below > self.area.bottom:
            return above
        if self.leon.vertical:
            return above if self.leon.vertical > 0 else below
        return min(above, below, key=lambda row: abs(row - self.y))

    def get_behind_leon(self, dt):
        """Walk around Leon until she is behind him."""
        row = self.clear_row()
        x = self.leon.x - self.leon.facing * ASHLEY_GAP
        y = self.leon.y
        # No space behind him at the edge: stand in another row.
        if not self.area.left <= x <= self.area.right:
            x = self.leon.x
            y = row

        if self.is_in_front():
            self.sidestep(x, row, dt)
            arrived = False
        else:
            arrived = self.move_toward(x, y, ASHLEY_SPEED, dt)

        # If he walks on and she is safe, follow him normally.
        leon_walks = self.leon.action == "walk"
        if arrived or leon_walks and not self.is_in_the_way():
            self.wait_for_leon()

    def wait_for_leon(self):
        """Stand still until Leon walks on, on a new trail."""
        self.dodging = False
        self.waiting = True
        self.trail.clear()
        self.footstep = self.leon.pos

    def sidestep(self, x, row, dt):
        """Leave Leon's row first, then walk past him."""
        step = ASHLEY_SPEED * dt
        dy = clamp(row - self.y, -step, step)
        step -= abs(dy)
        self.x += clamp(x - self.x, -step, step)
        self.y += dy

    def leave(self, side):
        """Start running off the screen on one side."""
        self.facing = side
        self.exit = (outside(side), self.y)

    def can_be_hurt(self):
        """Return False while she is carried or has left."""
        return not self.captor and not self.exit

    def get_grabbed(self, zombie):
        """Get picked up by a zombie."""
        self.captor = zombie
        self.ride()
        audio.play("ashley/ashley_kidnap")

    def ride(self):
        """Hang over the zombie's shoulder while he runs."""
        zombie = self.captor
        self.facing = zombie.facing
        self.show("idle", 1)
        self.angle = 90 * zombie.facing
        self.pos = (zombie.x + 40 * zombie.facing, zombie.y - 36)

    def get_released(self):
        """Stand up where the zombie dropped her."""
        x = self.limit_x(self.captor.x)
        y = self.limit_y(self.captor.y)
        self.captor = None
        self.safe_time = SAFE_TIME
        self.notice_time = 0
        self.angle = 0
        self.pos = (x, y)
        self.wait_for_leon()

    def burn(self, in_fire, dt):
        """Get burned after ASHLEY_BURN_TIME without a break."""
        if in_fire and self.can_be_hurt():
            self.burn_time += dt
        else:
            self.burn_time = 0
        if self.burn_time >= ASHLEY_BURN_TIME:
            self.get_burned()

    def get_burned(self):
        """Die from the fire."""
        self.die(-self.facing)

    def get_cut(self, direction):
        """Die from an axe."""
        audio.play("projectiles/axe/impact")
        self.die(direction)

    def get_shot(self, direction):
        """Die from one of Leon's bullets."""
        self.die(direction)

    def die(self, direction):
        """Fall over and lose the game."""
        self.fall(direction)
        self.level.lose("ashley/ashley_kidnap")


class Enemy(Fighter):
    """An enemy that is always in exactly one state.

    A state is a method, such as walk or lunge, that runs every frame.
    enter() switches to another state and sets how long it lasts.
    """

    def __init__(self, level, name, pos, hitbox, hp, speed):
        super().__init__(level, name, pos, hitbox, hp)
        self.leon = level.leon
        self.ashley = level.ashley
        self.speed = speed
        self.state = self.rest
        self.time_left = 0

    def walk(self, dt):
        """Come closer, and attack when it is time."""
        raise NotImplementedError

    def get_shot(self, direction):
        """Take a bullet that flies right (1) or left (-1)."""
        raise NotImplementedError

    def enter(self, state, duration=0):
        """Switch to another state."""
        self.state = state
        self.time_left = duration
        self.angle = 0

    def update(self, dt):
        """Run the current state."""
        self.time_left -= dt
        self.state(dt)

    def play(self, action, frames, duration):
        """Spread the pictures of an animation over a time."""
        progress = 1 - max(0, self.time_left) / duration
        index = min(int(progress * len(frames)), len(frames) - 1)
        self.show(action, frames[index])

    def point(self, offset):
        """Return a point on the body, such as the hand."""
        x, y = offset
        return self.x + x * self.facing, self.y - y

    def rest(self, dt):
        """Stand still until the time is up, then walk."""
        self.animate("idle", dt)
        if self.time_left <= 0:
            self.enter(self.walk)

    def lie_dead(self, dt):
        """Do nothing."""


class Zombie(Enemy):
    """What all zombies share: doors, damage and dying."""

    def __init__(self, level, kind, pos):
        super().__init__(
            level,
            f"zombie/zombie_{kind}",
            pos,
            ZOMBIE_HITBOX,
            ZOMBIE_HP,
            ZOMBIE_SPEEDS[level.name],
        )
        self.stumble_in = random.randint(*STUMBLE_BULLETS)
        self.door = self.x
        if self.is_in_door():
            self.time_left = DOOR_TIME

    def is_in_door(self):
        """Return True if he still stands in a house door."""
        return self.y < self.area.top

    def draw_behind(self):
        """Draw the open door while he stands in it."""
        if self.is_in_door():
            door = Rect((self.door - 28, 80), (58, 76))
            screen.draw.filled_rect(door, BLACK)

    def walk_toward(self, x, y, dt):
        """Walk toward (x, y), but not into other zombies."""
        self.move_toward(x, y, self.speed, dt)
        if not self.is_in_door():
            self.keep_apart(dt)
        self.animate("walk", dt)

    def keep_apart(self, dt):
        """Step up or down if another zombie is too close."""
        # Half speed, so they separate without shaking.
        push = self.speed * dt / 2
        for other in self.level.enemies:
            if other is self or not other.alive:
                continue
            if math.dist(self.pos, other.pos) < ZOMBIE_SPACING:
                self.y += push if self.y > other.y else -push
        self.y = self.limit_y(self.y)

    def stumble(self, dt):
        """Lean over and do nothing until the time is up."""
        self.show("idle", 1)
        self.angle = 15 * self.facing
        if self.time_left <= 0:
            self.enter(self.rest)

    def get_shot(self, direction):
        """Lose 1 HP, or everything with a lucky headshot."""
        is_headshot = random.random() < HEADSHOT_CHANCE
        self.lose_hp(self.hp if is_headshot else 1, direction)
        if not self.alive:
            return

        self.x += KNOCKBACK * direction
        self.stumble_in -= 1
        if self.stumble_in == 0:
            self.stumble_in = random.randint(*STUMBLE_BULLETS)
            if self.leon.captor is not self:
                self.enter(self.stumble, STUMBLE_TIME)

    def get_burned(self):
        """Lose 1 HP."""
        self.lose_hp(1, -self.facing)

    def lose_hp(self, damage, direction):
        """Groan and lose health."""
        audio.play("zombie/damaged")
        super().lose_hp(damage, direction)

    def die(self, direction):
        """Let go of Leon or Ashley and fall over."""
        for victim in (self.leon, self.ashley):
            if victim.captor is self:
                victim.get_released()
        self.enter(self.lie_dead, BODY_TIME)
        self.fall(direction)


class RegularZombie(Zombie):
    """A zombie that lunges at the nearest victim.

    He holds Leon until Leon breaks free. He carries Ashley away.
    """

    def __init__(self, level, pos):
        super().__init__(level, "regular", pos)
        self.patience = 0
        self.victim = None
        self.direction = (0, 0)

    def rest(self, dt):
        """Rest, then be patient for a random time."""
        super().rest(dt)
        self.patience = random.uniform(*LUNGE_PATIENCE)

    def walk(self, dt):
        """Walk to the nearest victim and lunge when close."""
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
        """Return Leon or Ashley, but nobody already held."""
        victims = [v for v in (self.leon, self.ashley) if not v.captor]
        return min(
            victims or [self.leon], key=lambda v: math.dist(self.pos, v.pos)
        )

    def prepare(self, dt):
        """Raise the arms as a warning, then lunge."""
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
        """Rush in a straight line and grab whoever is there."""
        dx, dy = self.direction
        step = LUNGE_SPEED * dt
        x = self.x + dx * step
        y = self.y + dy * step
        # From outside the screen he may lunge onto the floor.
        if self.area.left <= self.x <= self.area.right:
            x = self.limit_x(x)
        self.x = x
        self.y = self.limit_y(y)
        self.show("grab", 2)

        if self.can_reach(self.leon):
            self.pos = (self.leon.x - self.facing * HOLD_GAP, self.leon.y)
            self.enter(self.hold)
            self.leon.get_grabbed(self)
        elif self.can_reach(self.ashley):
            self.facing = self.way_out()
            self.enter(self.carry)
            self.ashley.get_grabbed(self)
        elif self.time_left <= 0:
            self.enter(self.rest, LUNGE_REST)

    def can_reach(self, victim):
        """Return True if the victim is close enough to grab."""
        reach_x, reach_y = GRAB_REACH
        return (
            victim.can_be_grabbed()
            and abs(victim.x - self.x) < reach_x
            and abs(victim.y - self.y) < reach_y
        )

    def hold(self, dt):
        """Hold Leon and shake him."""
        self.show("grab", 5 + int(-self.time_left * WALK_FPS) % 2)

    def way_out(self):
        """Return the side to run to with Ashley.

        This is the nearest side, unless it is so close that Leon would
        have no chance to save her.
        """
        nearest = -1 if self.x < WIDTH / 2 else 1
        distance = self.x if nearest < 0 else WIDTH - self.x
        return nearest if distance > CARRY_DISTANCE else -nearest

    def carry(self, dt):
        """Carry Ashley away. Off the screen, the game is lost."""
        self.x += self.facing * CARRY_SPEED * dt
        self.animate("walk", dt * 2)
        self.ashley.ride()
        if not -SCREEN_EDGE < self.x < WIDTH + SCREEN_EDGE:
            self.level.lose("ashley/ashley_death")

    def stumble(self, dt):
        """Stumble, then run on if he still has Ashley."""
        super().stumble(dt)
        if self.time_left <= 0 and self.ashley.captor is self:
            self.enter(self.carry)

    def get_shoved(self):
        """Fly back and be stunned when Leon breaks free."""
        x = self.limit_x(self.x - self.facing * SHOVE_DISTANCE)
        animate(self, duration=0.2, tween="decelerate", x=x)
        self.enter(self.stumble, STUN_TIME)


class ThrowingZombie(Zombie):
    """What axe and molotov zombies share: they throw things."""

    def __init__(self, level, kind, pos, throw_range, throw_pause):
        super().__init__(level, kind, pos)
        self.throw_range = throw_range
        self.throw_pause = throw_pause
        self.throw_wait = random.uniform(0, throw_pause[0] / 2)

    def throw(self):
        """Throw the weapon at Leon."""
        raise NotImplementedError

    def update(self, dt):
        """Count down to the next throw."""
        self.throw_wait -= dt
        super().update(dt)

    def can_throw(self):
        """Return True if it is time and Leon is in range."""
        nearest, farthest = self.throw_range
        return (
            self.throw_wait <= 0
            and not self.leon.captor
            and self.area.collidepoint(self.pos)
            and nearest < math.dist(self.pos, self.leon.pos) < farthest
        )

    def has_clear_shot(self):
        """Return True if nothing speaks against throwing."""
        return True

    def hand(self):
        """Return the position of the throwing hand."""
        return self.point(THROW_HAND)

    def aim(self, dt):
        """Hold the weapon up as a warning, then throw it."""
        self.look(self.leon.x - self.x, 4)
        self.play("throw", (1, 2), THROW_WARNING)
        if self.time_left <= 0 and self.has_clear_shot():
            self.throw()
            self.throw_wait = random.uniform(*self.throw_pause)
            self.enter(self.finish_throw, THROW_FINISH)
        elif self.time_left <= -THROW_PATIENCE:
            # No clear shot for too long: give up for now.
            self.throw_wait = THROW_PATIENCE
            self.enter(self.walk)

    def finish_throw(self, dt):
        """Show the rest of the throw."""
        self.play("throw", (3, 4, 5), THROW_FINISH)
        if self.time_left <= 0:
            self.enter(self.rearm, REARM_TIME)

    def rearm(self, dt):
        """Take out a new weapon, then walk on."""
        self.play("reload", (1, 2, 3), REARM_TIME)
        if self.time_left <= 0:
            self.enter(self.walk)


class AxeZombie(ThrowingZombie):
    """A zombie that throws axes and swings one up close."""

    def __init__(self, level, pos):
        super().__init__(level, "axe", pos, AXE_RANGE, AXE_PAUSE)
        self.has_swung = False

    def walk(self, dt):
        """Swing, throw, or walk to a spot next to Leon."""
        self.look(self.leon.x - self.x, 4)
        # A swing only works from the side, not from above or below.
        x = self.leon.x - self.facing * SWING_DISTANCE
        y = self.leon.y
        if self.can_swing():
            self.has_swung = False
            self.enter(self.swing, SWING_TIME)
        elif self.can_throw() and self.has_clear_shot():
            audio.play("zombie/axe_throw")
            self.enter(self.aim, THROW_WARNING)
        elif math.dist(self.pos, (x, y)) > 4:
            self.walk_toward(x, y, dt)
        else:
            self.animate("idle", dt)

    def can_swing(self):
        """Return True if a swing would reach Leon."""
        reach_x, reach_y = SWING_REACH
        return (
            not self.leon.captor
            and abs(self.leon.x - self.x) < reach_x
            and abs(self.leon.y - self.y) < reach_y
        )

    def has_clear_shot(self):
        """Return True if the axe would miss Ashley.

        When Leon dodges, Ashley walks onto his old spot and into the
        axe. So there must be space around her, and from far away Leon
        must be standing still.
        """
        # Her trail is empty once Leon has stood still for a moment.
        is_far = math.dist(self.pos, self.leon.pos) > AXE_RISKY_RANGE
        if is_far and self.ashley.trail and not self.ashley.captor:
            return False

        # The axe flies on, so check the line behind Leon as well.
        start_x, start_y = self.hand()
        x, y = self.leon.body().center
        behind_leon = (2 * x - start_x, 2 * y - start_y)
        space = self.ashley.body().inflate(AXE_SPACE, AXE_SPACE)
        return not space.clipline((start_x, start_y), behind_leon)

    def throw(self):
        """Throw an axe at Leon."""
        target = self.leon.body().center
        axe = Axe(self.level, self.hand(), target, self.facing)
        self.level.projectiles.append(axe)

    def swing(self, dt):
        """Swing the axe. Only Leon can get hurt, and once."""
        self.play("melee", SWING_FRAMES, SWING_TIME)
        if not self.has_swung and self.time_left <= SWING_HIT:
            self.has_swung = True
            is_in_front = (self.leon.x - self.x) * self.facing > -10
            if self.can_swing() and is_in_front:
                self.leon.get_cut(self.facing)
        if self.time_left <= 0:
            self.enter(self.rest, SWING_REST)


class MolotovZombie(ThrowingZombie):
    """A zombie that sets the floor on fire from a distance."""

    def __init__(self, level, pos):
        super().__init__(level, "molotov", pos, MOLOTOV_RANGE, MOLOTOV_PAUSE)

    def walk(self, dt):
        """Throw if it is time, or come closer to Leon."""
        self.look(self.leon.x - self.x, 4)
        if self.can_throw():
            self.enter(self.aim, THROW_WARNING)
        elif math.dist(self.pos, self.leon.pos) > MOLOTOV_DISTANCE:
            self.walk_toward(self.leon.x, self.leon.y, dt)
        else:
            self.animate("idle", dt)

    def throw(self):
        """Throw a bottle at the spot where Leon stands."""
        bottle = Bottle(self.level, self.hand(), self.leon.pos)
        self.level.projectiles.append(bottle)

    def get_shot(self, direction):
        """Get hurt, and catch fire if the bottle was up."""
        has_bottle_up = self.state == self.aim
        super().get_shot(direction)
        if has_bottle_up:
            self.level.hazards.append(Fire(self.pos))
            self.show("throw", 5)
            if self.alive:
                self.enter(self.panic, PANIC_TIME)

    def panic(self, dt):
        """Flail around in the fire."""
        self.show("throw", 5)
        self.angle = 15 if int(self.time_left * WALK_FPS) % 2 else -15
        if self.time_left <= 0:
            self.enter(self.rearm, REARM_TIME)


ZOMBIE_KINDS = {
    "regular": RegularZombie,
    "axe": AxeZombie,
    "molotov": MolotovZombie,
}


class Serena(Enemy):
    """The final boss. She follows Leon and has two attacks.

    Her acid lands where Leon stood and never dries. Her tentacles
    strike the spot she aimed at, so Leon has to keep moving.
    """

    def __init__(self, level, side):
        super().__init__(
            level,
            "serena/boss",
            (outside(side), LEVEL_START[1]),
            SERENA_HITBOX,
            SERENA_HP,
            SERENA_SPEED,
        )
        self.facing = -side
        self.acid_wait = 0
        self.target = self.leon.pos

    def update(self, dt):
        """Count down to the next acid."""
        self.acid_wait -= dt
        super().update(dt)

    def walk(self, dt):
        """Follow Leon, and attack after a pause."""
        self.look(self.leon.x - self.x, 8)
        distance = math.dist(self.pos, self.leon.pos)
        if distance > SERENA_DISTANCE:
            self.move_toward(self.leon.x, self.leon.y, self.speed, dt)
            self.animate("walk", dt)
        else:
            self.animate("idle", dt)
        if self.time_left <= 0:
            self.attack(distance < LASH_RANGE)

    def attack(self, in_range):
        """Choose between acid and tentacles."""
        # Tentacles can't reach him far away, but acid can.
        wants_acid = not in_range or random.random() < ACID_CHANCE
        if wants_acid and self.acid_wait <= 0:
            audio.play("serena/spit_acid")
            self.enter(self.gather_acid, ACID_WARNING)
        elif in_range:
            self.enter(self.raise_tentacles, LASH_WARNING)

    def gather_acid(self, dt):
        """Form the acid ball as a warning, then throw it."""
        self.look(self.leon.x - self.x, 8)
        self.play("acid", (1, 1, 2, 2, 3, 3, 4), ACID_WARNING)
        if self.time_left <= 0:
            ball = AcidBall(self.level, self.point(ACID_HAND), self.leon.pos)
            self.level.projectiles.append(ball)
            self.acid_wait = random.uniform(*ACID_PAUSE)
            self.enter(self.finish_acid, ACID_FINISH)

    def finish_acid(self, dt):
        """Lower the arm."""
        self.show("acid", 5)
        self.recover()

    def raise_tentacles(self, dt):
        """Raise the tentacles as a warning, then aim."""
        self.look(self.leon.x - self.x, 8)
        self.play("tentacle", (1, 2), LASH_WARNING)
        if self.time_left <= 0:
            self.target = self.leon.body().center
            audio.play("serena/tecntacle")
            self.enter(self.take_aim, LASH_AIM)

    def take_aim(self, dt):
        """Wait a moment, so that Leon can still get away."""
        self.show("tentacle", 3)
        if self.time_left <= 0:
            shoulder = self.point(LASH_SHOULDER)
            lash = Lash(self.level, shoulder, self.target, self.y)
            self.level.projectiles.append(lash)
            self.enter(self.lash, LASH_TIME)

    def lash(self, dt):
        """Stand still while the tentacles are out."""
        self.play("tentacle", (4, 4, 4, 5, 6), LASH_TIME)
        self.recover()

    def recover(self):
        """Walk again after the attack, for a random time."""
        if self.time_left <= 0:
            self.enter(self.walk, random.uniform(*SERENA_PAUSE))

    def get_shot(self, direction):
        """Lose 1 HP. There are no lucky headshots here."""
        audio.play("serena/damaged")
        self.lose_hp(1, direction)

    def get_burned(self):
        """Do nothing: her own acid can't hurt her."""

    def die(self, direction):
        """Fall over and end the fight."""
        # Her body stays until the menu opens.
        self.enter(self.lie_dead, math.inf)
        self.show("idle", 1)
        self.fall(direction, SERENA_FALL_TIME)
        self.level.finish_fight()

    def draw_status(self):
        """Draw her health."""
        self.draw_health(SERENA_PANEL, RED, "Serena")



# 4. Projectiles and hazards


class Projectile(Actor):
    """Something that flies through a level until it is spent."""

    def __init__(self, level, image, pos, anchor=None):
        super().__init__(image, pos, anchor)
        self.level = level
        self.time = 0
        self.spent = False

    def update(self, dt):
        """Fly on, and do something on impact."""
        raise NotImplementedError

    def depth(self):
        """Return the y for sorting, like for characters."""
        return self.y

    def draw_behind(self):
        """Draw a mark on the floor, if there is one."""


class Bullet(Projectile):
    """A bullet from Leon's gun. It can hit Ashley too."""

    def __init__(self, level, pos, facing):
        super().__init__(level, BULLET_IMAGE, pos)
        self.facing = facing
        self.old_x = self.x

    def update(self, dt):
        """Fly on and hit the first target in the way."""
        self.old_x = self.x
        self.x += self.facing * BULLET_SPEED * dt
        if not 0 < self.x < WIDTH:
            self.spent = True

        targets = [enemy for enemy in self.level.enemies if enemy.alive]
        if self.level.ashley.can_be_hurt():
            targets.append(self.level.ashley)
        hit = [target for target in targets if target.is_hit_by(self)]
        if hit:
            self.spent = True
            # Only the closest one gets hit.
            first = min(hit, key=lambda target: abs(target.x - self.old_x))
            first.get_shot(self.facing)


class Axe(Projectile):
    """An axe that flies straight until it hits or is gone."""

    def __init__(self, level, pos, target, facing):
        self.side = "right" if facing > 0 else "left"
        image = f"projectiles/axe/projectile_axe_{self.side}_1"
        super().__init__(level, image, pos)
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.hypot(dx, dy) or 1
        self.speed = (dx / distance * AXE_SPEED, dy / distance * AXE_SPEED)
        self.facing = facing

    def update(self, dt):
        """Fly and spin, and hit Leon or Ashley."""
        old_pos = self.pos
        self.x += self.speed[0] * dt
        self.y += self.speed[1] * dt
        self.time += dt
        frame = int(self.time * PROJECTILE_FPS) % 8 + 1
        self.image = f"projectiles/axe/projectile_axe_{self.side}_{frame}"

        if not (-40 < self.x < WIDTH + 40 and -40 < self.y < HEIGHT + 40):
            self.spent = True

        # Check the whole way since the last frame.
        path = (old_pos, self.pos)
        leon = self.level.leon
        ashley = self.level.ashley
        if leon.body().inflate(AXE_SIZE, AXE_SIZE).clipline(path):
            self.spent = True
            leon.get_cut(self.facing)
        elif ashley.can_be_hurt() and ashley.body().clipline(path):
            self.spent = True
            ashley.get_cut(self.facing)

    def depth(self):
        """Sort it by the floor below it, not by its height."""
        return self.y + 30


class Lob(Projectile):
    """Something thrown in a high arc at a spot on the floor."""

    def __init__(self, level, sprite, frames, area, pos, target):
        super().__init__(level, f"{sprite}_{frames[0]}", pos)
        self.sprite = sprite
        self.frames = frames
        self.area = area
        self.start = pos
        self.target = target

    def land(self):
        """Do something to the floor where it lands."""
        raise NotImplementedError

    def update(self, dt):
        """Follow the arc, and land at the end of it."""
        self.time += dt
        progress = min(1, self.time / LOB_TIME)
        start_x, start_y = self.start
        x, y = self.target
        # 0 at the start and the end, highest in the middle.
        arc = 4 * LOB_HEIGHT * progress * (1 - progress)
        self.pos = (
            start_x + (x - start_x) * progress,
            start_y + (y - start_y) * progress - arc,
        )
        index = int(self.time * PROJECTILE_FPS) % len(self.frames)
        self.image = f"{self.sprite}_{self.frames[index]}"
        if progress == 1:
            self.spent = True
            self.land()

    def depth(self):
        """Sort it by the spot where it will land."""
        return self.target[1]

    def draw_behind(self):
        """Draw the growing ring where it will land."""
        size = 0.4 + 0.6 * min(1, self.time / LOB_TIME)
        width, height = (side * size for side in self.area)
        draw_ellipse(self.target, width, height, ORANGE)
        draw_ellipse(
            self.target, width - BORDER_WIDTH, height - BORDER_WIDTH, BLACK
        )


class Bottle(Lob):
    """A molotov that starts a fire."""

    def __init__(self, level, pos, target):
        sprite = "projectiles/molotov/projectile_bottle"
        super().__init__(level, sprite, range(1, 9), FIRE_SIZE, pos, target)

    def land(self):
        """Start the fire."""
        self.level.hazards.append(Fire(self.target))


class AcidBall(Lob):
    """Serena's acid, which leaves a puddle."""

    def __init__(self, level, pos, target):
        sprite = "projectiles/acid/projectile_acid"
        super().__init__(level, sprite, (2, 3), PUDDLE_SIZE, pos, target)

    def land(self):
        """Leave the puddle."""
        self.level.hazards.append(Puddle(self.target))


class Lash(Projectile):
    """Serena's two tentacles, stretching out and back."""

    def __init__(self, level, pos, target, ground_y):
        image = "serena/fx_tentacle_lash_1"
        super().__init__(level, image, pos, LASH_ANCHOR)
        self.direction = self.angle_to(target)
        self.angle = self.direction
        self.ground_y = ground_y
        self.has_hit = False

    def update(self, dt):
        """Show the next picture, and hit Leon only once."""
        self.time += dt
        frame = int(self.time * LASH_FPS)
        if frame >= len(LASH_REACH):
            self.spent = True
            return

        self.image = f"serena/fx_tentacle_lash_{frame + 1}"
        # A new image is not rotated yet.
        self.angle = self.direction
        leon = self.level.leon
        if not self.has_hit and self.touches(leon, LASH_REACH[frame]):
            self.has_hit = True
            leon.get_lashed(1 if leon.x > self.x else -1)

    def touches(self, character, reach):
        """Return True if the tentacles reach the character.

        This splits the way to the character in two: how far it is ahead
        in the direction of the tentacles, and how far to the side.
        """
        x, y = character.body().center
        dx = x - self.x
        dy = y - self.y
        angle = math.radians(self.direction)
        ahead = dx * math.cos(angle) - dy * math.sin(angle)
        aside = dx * math.sin(angle) + dy * math.cos(angle)
        return 0 <= ahead < reach and abs(aside) < LASH_WIDTH / 2

    def depth(self):
        """Draw the tentacles right behind Serena."""
        return self.ground_y - 1


class Flame(Actor):
    """One flame of a fire."""

    def __init__(self, pos, delay):
        super().__init__(
            "projectiles/molotov/fx_fire_1", pos, ("center", "bottom")
        )
        self.delay = delay

    def burn(self, time):
        """Grow, flicker and go out."""
        frames = (2, 3, 4, 3)
        frame = frames[int(time * FIRE_FPS + self.delay) % len(frames)]
        if time < 0.1 or time > FIRE_TIME - 0.1:
            frame = 1
        elif time > FIRE_TIME - 0.4:
            frame = 5
        self.image = f"projectiles/molotov/fx_fire_{frame}"

    def depth(self):
        """Return the y for sorting, like for characters."""
        return self.y


class Hazard:
    """A dangerous spot on the floor, shaped like an ellipse."""

    def __init__(self, pos, area):
        self.pos = pos
        self.area = area
        self.time = 0
        self.spent = False
        self.flames = []

    def update(self, dt):
        """Count how long it has been there."""
        self.time += dt

    def touches(self, character):
        """Return True if the feet are inside the ellipse."""
        width, height = self.area
        dx = (character.x - self.pos[0]) / width
        dy = (character.y - self.pos[1]) / height
        return dx * dx + dy * dy < 1

    def draw_behind(self):
        """Draw what lies flat on the floor, if there is anything."""


class Fire(Hazard):
    """The fire of a molotov. It goes out after FIRE_TIME."""

    def __init__(self, pos):
        super().__init__(pos, FIRE_SIZE)
        x, y = pos
        self.flames = [
            Flame((x + dx, y + dy + 4), i) for i, (dx, dy) in enumerate(FLAMES)
        ]
        audio.play("projectiles/molotov/impact")

    def update(self, dt):
        """Move the flames."""
        super().update(dt)
        self.spent = self.time >= FIRE_TIME
        for flame in self.flames:
            flame.burn(self.time)


class Puddle(Hazard):
    """Serena's acid on the floor. It stays for the whole fight."""

    def __init__(self, pos):
        super().__init__(pos, PUDDLE_SIZE)
        x, y = pos
        self.splash = Actor(
            "projectiles/acid/fx_acid_splash_1",
            (x, y + 12),
            ("center", "bottom"),
        )
        audio.play("projectiles/acid/splash")

    def draw_behind(self):
        """Draw the splash once, and ripples after that."""
        frame = int(self.time * SPLASH_FPS) + 1
        if frame > 2:
            frame = 3 + int(self.time * RIPPLE_FPS) % 2
        self.splash.image = f"projectiles/acid/fx_acid_splash_{frame}"
        self.splash.draw()


# 5. Waves and scenes

class Waves:
    """The waves of zombies in a level."""

    def __init__(self, level):
        self.level = level
        self.left = random.randint(*LEVEL_WAVES[level.name])
        self.zombies_left = 0
        self.pause = 0
        self.finished = False

    def update(self, dt):
        """Send a zombie, start a wave or finish the level."""
        self.pause -= dt
        if self.pause > 0 or self.finished:
            return

        # Fewer zombies come while Leon is badly hurt.
        crowd = LOW_HP_ZOMBIES if self.level.leon.is_low() else 1
        if self.zombies_left > 0:
            self.zombies_left -= 1
            self.pause = random.uniform(*ZOMBIE_PAUSE) / crowd
            self.send_zombie()
        elif any(enemy.alive for enemy in self.level.enemies):
            return
        elif self.left > 0:
            self.left -= 1
            size = random.randint(*WAVE_ZOMBIES[self.level.name])
            self.zombies_left = max(1, round(size * crowd))
            self.pause = WAVE_PAUSE
        else:
            self.finished = True
            self.level.finish()

    def send_zombie(self):
        """Add a random zombie at a door or at the screen's edge."""
        spots = [(x, DOOR_Y) for x in DOORS.get(self.level.name, ())]
        for x in (-SCREEN_EDGE, WIDTH + SCREEN_EDGE):
            y = random.randint(WALK_AREA.top, WALK_AREA.bottom)
            spots.append((x, y))

        # Use a spot far away from both, if there is one.
        far_spots = [
            spot for spot in spots
            if math.dist(spot, self.level.leon.pos) > SPAWN_DISTANCE
            and math.dist(spot, self.level.ashley.pos) > SPAWN_DISTANCE
        ]
        # Choose the kind with the chances from ZOMBIE_MIX.
        mix = ZOMBIE_MIX[self.level.name]
        kind = random.choices(list(mix), list(mix.values()))[0]
        spot = random.choice(far_spots or spots)
        self.level.enemies.append(ZOMBIE_KINDS[kind](self.level, spot))


class Scene:
    """A conversation. Everything else stands still meanwhile.

    The text is typed letter by letter. Any button shows the next line.
    After the last line, finish() runs.
    """

    def __init__(self, level, lines):
        self.level = level
        self.leon = level.leon
        self.ashley = level.ashley
        self.lines = lines
        self.index = 0
        self.time = 0

    def update(self, dt):
        """Move whoever takes part, and then talk."""
        raise NotImplementedError

    def finish(self):
        """Go on with the game after the last line."""
        raise NotImplementedError

    def talk(self, dt):
        """Type the line while Leon and Ashley look at each other."""
        self.time += dt
        self.leon.look(self.ashley.x - self.leon.x, 0)
        self.ashley.look(self.leon.x - self.ashley.x, 0)

    def can_continue(self):
        """Return True once the whole line is shown."""
        text = self.lines[self.index][1]
        return self.time > len(text) / LETTERS_PER_SECOND + TALK_PAUSE

    def press_button(self):
        """Show the next line, or finish after the last one."""
        if not self.can_continue():
            return
        if self.index + 1 < len(self.lines):
            self.index += 1
            self.time = 0
        else:
            self.finish()

    def draw(self):
        """Draw the box with the name, the text and the hint."""
        if self.time == 0:
            return

        name, text = self.lines[self.index]
        text = text[:int(self.time * LETTERS_PER_SECOND)]
        draw_box(TALK_PANEL, PLUM, ORANGE)
        area = TALK_PANEL.inflate(-48, -32)
        screen.draw.text(name, topleft=area.topleft, fontsize=36, color=GOLD)
        screen.draw.text(text, midleft=area.midleft, fontsize=48, color=CREAM)
        if self.can_continue():
            screen.draw.text(
                "Press any button to continue",
                bottomright=area.bottomright,
                fontsize=32,
                color=ORANGE,
            )


class BossScene(Scene):
    """Serena comes in and Leon sends Ashley away."""

    def __init__(self, level, side):
        super().__init__(level, BOSS_LINES)
        self.side = side
        self.roar_left = ROAR_TIME
        self.leon.facing = side
        self.ashley.facing = side

    def update(self, dt):
        """Let Serena walk in and roar, then start talking."""
        self.leon.animate("idle", dt)
        self.ashley.animate("idle", dt)
        serena = self.level.serena
        x = WIDTH / 2 + self.side * SERENA_START
        if not serena.move_toward(x, serena.y, serena.speed, dt):
            serena.animate("walk", dt)
        elif self.roar_left > 0:
            self.roar_left -= dt
            serena.show("tentacle", 2)
        else:
            serena.animate("idle", dt)
            self.talk(dt)

    def finish(self):
        """Start the fight."""
        self.level.start_fight(self.side)


class EndingScene(Scene):
    """Ashley comes back after the boss fight."""

    def __init__(self, level):
        super().__init__(level, ENDING_LINES)
        side = 1 if self.ashley.x > self.leon.x else -1
        x = self.leon.x + side * ASHLEY_GAP
        # Use Leon's other side if there is no floor here.
        if not WALK_AREA.left <= x <= WALK_AREA.right:
            x = self.leon.x - side * ASHLEY_GAP
        self.meeting_place = (x, self.leon.y)

    def update(self, dt):
        """Let Ashley run to Leon, then start talking."""
        self.leon.look(self.ashley.x - self.leon.x, 0)
        self.leon.animate("idle", dt)
        old_x = self.ashley.x
        if self.ashley.move_toward(*self.meeting_place, ASHLEY_SPEED, dt):
            self.ashley.animate("idle", dt)
            self.talk(dt)
        else:
            self.ashley.look(self.ashley.x - old_x, 0)
            self.ashley.animate("walk", dt)

    def finish(self):
        """Show the win screen."""
        self.level.win()


# 6. Windows

class Button:
    """A menu button that does something when it is clicked."""

    def __init__(self, label, rect, action):
        self.label = label
        self.rect = rect
        self.action = action

    def contains(self, pos):
        """Return True if a position is on the button."""
        return self.rect.collidepoint(pos)

    def draw(self, is_hovered):
        """Draw the button, brighter if the mouse is on it."""
        if is_hovered:
            fill = BUTTON_HOVER_COLOR
            border = BORDER_HOVER_COLOR
            text = TEXT_HOVER_COLOR
        else:
            fill = BUTTON_COLOR
            border = BORDER_COLOR
            text = TEXT_COLOR

        draw_box(self.rect, fill, border)
        screen.draw.text(
            self.label, center=self.rect.center, fontsize=56, color=text
        )


class SoundButton(Button):
    """The round button that turns the music and sounds on or off."""

    def __init__(self, center):
        rect = Rect((0, 0), (2 * SOUND_RADIUS, 2 * SOUND_RADIUS))
        rect.center = center
        super().__init__("Sound", rect, audio.toggle)

    def contains(self, pos):
        """Return True if a position is inside the circle."""
        return math.dist(pos, self.rect.center) <= SOUND_RADIUS

    def draw(self, is_hovered):
        """Draw a note, crossed out if the sound is off."""
        border = BORDER_HOVER_COLOR if is_hovered else BORDER_COLOR
        if audio.is_on:
            fill = SOUND_ON_HOVER_COLOR if is_hovered else SOUND_ON_COLOR
            note = PLUM
        else:
            fill = SOUND_OFF_HOVER_COLOR if is_hovered else SOUND_OFF_COLOR
            note = TEXT_HOVER_COLOR if is_hovered else TEXT_COLOR

        x, y = self.rect.center
        screen.draw.filled_circle((x, y), SOUND_RADIUS, border)
        screen.draw.filled_circle((x, y), SOUND_RADIUS - BORDER_WIDTH, fill)

        # The note.
        screen.draw.filled_circle((x - 14, y + 16), 8, note)
        screen.draw.filled_circle((x + 12, y + 16), 8, note)
        screen.draw.filled_rect(Rect((x - 10, y - 20), (4, 36)), note)
        screen.draw.filled_rect(Rect((x + 16, y - 20), (4, 36)), note)
        screen.draw.filled_rect(Rect((x - 10, y - 20), (30, 8)), note)

        if not audio.is_on:
            # Six thin lines next to each other look like a thick one.
            for offset in range(-3, 3):
                start = (x - 28 + offset, y + 28)
                end = (x + 28 + offset, y - 28)
                screen.draw.line(start, end, note)


class Window:
    """Whatever fills the screen: the menu, the controls or a level."""

    music_volume = MENU_MUSIC_VOLUME

    def __init__(self, game, name):
        self.game = game
        self.name = name
        self.buttons = []
        # The button under the mouse, if any.
        self.hovered = None

    def update(self, dt):
        """Move things. A window without moving things does nothing."""

    def close(self):
        """Clean up before another window opens."""

    def draw(self):
        """Draw the background and the buttons."""
        screen.blit(WINDOW_BACKGROUNDS[self.name], (0, 0))
        for button in self.buttons:
            button.draw(button is self.hovered)

    def button_at(self, pos):
        """Return the button at a position, or None."""
        for button in self.buttons:
            if button.contains(pos):
                return button
        return None

    def move_mouse(self, pos):
        """Highlight the button under the mouse."""
        button = self.button_at(pos)
        if button is not self.hovered:
            self.hovered = button
            if button:
                audio.play("ui/hover")

    def click(self, pos, mouse_button):
        """Press the button at a position with a left click."""
        button = self.button_at(pos)
        if button and mouse_button == mouse.LEFT:
            audio.play("ui/click")
            button.action()

    def press_key(self, key):
        """Go back to the menu with Escape."""
        if key == keys.ESCAPE:
            self.game.open_menu()


class Menu(Window):
    """The main menu."""

    def __init__(self, game):
        super().__init__(game, "Menu")
        labels = ("Play", "Controls", "Exit")
        actions = (game.start, game.open_controls, game.exit)
        rect = Rect(
            ((WIDTH - BUTTON_WIDTH) // 2, MENU_TOP),
            (BUTTON_WIDTH, BUTTON_HEIGHT),
        )
        for label, action in zip(labels, actions):
            self.buttons.append(Button(label, rect, action))
            rect = rect.move(0, BUTTON_HEIGHT + BUTTON_GAP)
        center = (WIDTH // 2, rect.top + SOUND_RADIUS)
        self.buttons.append(SoundButton(center))


class Controls(Window):
    """The window that explains the keys."""

    def __init__(self, game):
        super().__init__(game, "Controls")
        rect = Rect(
            (40, HEIGHT - BUTTON_HEIGHT - 20),
            (BUTTON_WIDTH - 40, BUTTON_HEIGHT),
        )
        self.buttons.append(Button("Back", rect, game.open_menu))


class Level(Window):
    """A level that is being played, with everyone and everything in it.

    It also knows how the story goes on: from the last wave to the next
    level, or through the boss fight to the win screen.
    """

    music_volume = LEVEL_MUSIC_VOLUME

    def __init__(self, game, name):
        super().__init__(game, name)
        x, y = LEVEL_START
        self.leon = Leon(self, (x, y))
        self.ashley = Ashley(self, (x - ASHLEY_GAP, y))
        self.serena = None
        self.enemies = []
        self.bullets = []
        self.projectiles = []
        self.hazards = []
        self.waves = Waves(self)
        # The conversation that is going on, if any.
        self.scene = None
        self.is_lost = False
        self.is_won = False

    def close(self):
        """Forget everything that was planned for later."""
        self.cancel_plans()

    def press_key(self, key):
        """Pass the key on to the conversation or to Leon."""
        if key == keys.ESCAPE:
            super().press_key(key)
        elif self.scene:
            self.scene.press_button()
        elif not self.is_lost and not self.is_won:
            self.leon.press_key(key)

    def click(self, pos, mouse_button):
        """Continue a conversation with any mouse button."""
        if self.scene:
            self.scene.press_button()

    def update(self, dt):
        """Move everything, unless people talk or the game is over."""
        dt = min(dt, MAX_FRAME_TIME)
        if self.scene:
            self.scene.update(dt)
        elif self.is_lost or self.is_won:
            self.stand_still(dt)
        else:
            self.waves.update(dt)
            self.move_everything(dt)
            self.burn_characters(dt)
            self.clean_up()

    def characters(self):
        """Return Leon, Ashley and all enemies."""
        return [self.leon, self.ashley, *self.enemies]

    def stand_still(self, dt):
        """Let everyone who is left just stand there."""
        for character in self.characters():
            if character.alive and not character.captor:
                character.animate("idle", dt)
        for hazard in self.hazards:
            hazard.update(dt)

    def move_everything(self, dt):
        """Let everyone and everything do one step."""
        for group in (
            (self.leon, self.ashley),
            self.enemies,
            self.bullets,
            self.projectiles,
            self.hazards,
        ):
            # A copy, because the lists can change meanwhile.
            for item in tuple(group):
                item.update(dt)

    def burn_characters(self, dt):
        """Burn everyone who stands in fire or acid."""
        for character in self.characters():
            if character.alive:
                in_fire = any(
                    hazard.touches(character) for hazard in self.hazards
                )
                character.burn(in_fire, dt)

    def clean_up(self):
        """Remove bodies after a while, and everything that is spent."""
        self.enemies[:] = [
            enemy for enemy in self.enemies
            if enemy.alive or enemy.time_left > 0
        ]
        for group in (self.bullets, self.projectiles, self.hazards):
            group[:] = [item for item in group if not item.spent]

    def cancel_plans(self):
        """Cancel everything the clock was going to call later."""
        for plan in (
            self.start_boss_scene,
            self.start_ending,
            self.open_next_level,
            self.game.open_menu,
        ):
            clock.unschedule(plan)

    def go_quiet(self):
        """Remove everything that flies, and stop music and sounds."""
        self.bullets.clear()
        self.projectiles.clear()
        audio.stop_long_sounds()
        audio.stop_music()

    def lose(self, sound):
        """Lose the game with a death sound, then open the menu."""
        if self.is_lost:
            return
        self.is_lost = True
        self.cancel_plans()
        self.go_quiet()
        audio.play(sound)
        pause = max(DEATH_PAUSE, audio.length(sound))
        clock.schedule_unique(self.game.open_menu, pause)

    def finish(self):
        """Go on to the next level, or to Serena after the last one."""
        self.go_quiet()
        self.hazards.clear()
        if self.name == LEVELS[-1]:
            clock.schedule_unique(self.start_boss_scene, BODY_TIME)
        else:
            audio.play("misc/advance")
            pause = audio.length("misc/advance")
            clock.schedule_unique(self.open_next_level, pause)

    def open_next_level(self):
        """Open the level after this one."""
        self.game.open_level(LEVELS[LEVELS.index(self.name) + 1])

    def start_boss_scene(self):
        """Heal Leon and let Serena in on the side away from him."""
        self.go_quiet()
        self.leon.recover()
        side = 1 if self.leon.x < WIDTH / 2 else -1
        self.serena = Serena(self, side)
        self.enemies[:] = [self.serena]
        self.scene = BossScene(self, side)
        audio.play("serena/roar")

    def start_fight(self, side):
        """Send Ashley off and let Serena attack."""
        self.scene = None
        self.leon.facing = side
        self.ashley.leave(-side)
        self.serena.enter(self.serena.walk, FIGHT_PAUSE)
        audio.play_music(WINDOW_MUSIC[self.name], self.music_volume)

    def finish_fight(self):
        """Clear the arena, then wait until Serena's last cry ends."""
        self.go_quiet()
        self.hazards.clear()
        audio.play("serena/death")
        clock.schedule_unique(self.start_ending, audio.length("serena/death"))

    def start_ending(self):
        """Start the last conversation."""
        self.go_quiet()
        self.leon.reload_left = 0
        self.scene = EndingScene(self)

    def win(self):
        """Show the win screen, then open the menu."""
        self.scene = None
        self.is_won = True
        audio.play("misc/victory")
        pause = audio.length("misc/victory")
        clock.schedule_unique(self.game.open_menu, pause)

    def draw(self):
        """Draw the level from back to front."""
        super().draw()
        for item in (*self.enemies, *self.hazards, *self.projectiles):
            item.draw_behind()

        # Whoever stands lower on the screen is drawn later.
        actors = [*self.characters(), *self.projectiles]
        for hazard in self.hazards:
            actors += hazard.flames
        for actor in sorted(actors, key=lambda actor: actor.depth()):
            actor.draw()
        for bullet in self.bullets:
            bullet.draw()

        self.leon.draw_status()
        if self.scene:
            self.scene.draw()
        elif self.serena and self.serena.alive:
            self.serena.draw_status()
        if self.is_won:
            self.draw_result("You win!", GOLD)
        elif self.is_lost:
            self.draw_result("Game over", SCARLET)

    def draw_result(self, text, color):
        """Draw how the game ended, in big letters."""
        screen.draw.text(
            text,
            center=(WIDTH // 2, HEIGHT // 2 - 40),
            fontsize=160,
            color=color,
            owidth=1,
            ocolor=PLUM,
        )


# 7. The game, and the functions that Pygame Zero calls


class Game:
    """The whole game. It shows one window at a time."""

    def __init__(self):
        self.mouse_pos = (0, 0)
        self.window = None
        self.open_menu()

    def open(self, window):
        """Close the current window and show another one."""
        if self.window:
            self.window.close()
        self.window = window
        window.hovered = window.button_at(self.mouse_pos)
        audio.stop_long_sounds()
        audio.play_music(WINDOW_MUSIC[window.name], window.music_volume)

    def open_menu(self):
        """Open the main menu."""
        self.open(Menu(self))

    def open_controls(self):
        """Open the controls."""
        self.open(Controls(self))

    def open_level(self, name):
        """Open a level."""
        self.open(Level(self, name))

    def start(self):
        """Start a new game with the first level."""
        self.open_level(LEVELS[0])

    def exit(self):
        """Close the game once the click sound has been heard."""
        clock.schedule_unique(self.quit, 0.25)

    def quit(self):
        """Close the game."""
        quit()

    def move_mouse(self, pos):
        """Remember the mouse position and tell the window."""
        self.mouse_pos = pos
        self.window.move_mouse(pos)


audio = Audio()
game = Game()


def update(dt):
    """Move everything. Pygame Zero calls this for every frame."""
    game.window.update(dt)


def draw():
    """Draw the window. Pygame Zero calls this after update()."""
    game.window.draw()


def on_mouse_move(pos):
    """Pygame Zero calls this when the mouse moves."""
    game.move_mouse(pos)


def on_mouse_down(pos, button):
    """Pygame Zero calls this when a mouse button is pressed."""
    game.window.click(pos, button)


def on_key_down(key):
    """Pygame Zero calls this when a key is pressed."""
    game.window.press_key(key)


pgzrun.go()
import math

import pgzrun
import pygame

WIDTH = 640
HEIGHT = 360
TITLE = "Escort Baby Eagle"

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


def change_window(new_window):
    global window, music_track

    window = new_window
    set_hovered_button(button_at(mouse_pos))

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


def draw():
    screen.blit(WINDOW_BACKGROUNDS[window], (0, 0))

    if window == "Menu":
        draw_menu()
    elif window == "Controls":
        draw_button(back_button, "Back", "back")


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


play_music()

pgzrun.go()
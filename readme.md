# 🧟 Escort Baby Eagle

A top-down zombie shooter made with Pygame Zero. You play as Leon. Keep Ashley alive through three levels, then face Serena on your own.

## 🎮 How to Run It

You need Python 3.10, 3.11, 3.12 or 3.13.

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Install Pygame Zero:

   ```bash
   pip install pgzero
   ```

4. Start the game:

   ```bash
   python __main__.py
   ```

## 🕹️ Controls

| Key | What it does |
| --- | --- |
| W A S D | Move |
| Space | Shoot |
| R | Reload (Leon stands still while reloading) |
| The key shown above Leon | Break free when a zombie grabs him |
| Esc | Back to the main menu |

The round button in the main menu turns the music on and off.

## 🧩 How to Play

Clear every wave of zombies to finish a level. Beat Serena to win. If Leon or Ashley dies, or a zombie carries Ashley off the screen, the game is over and you start again from Level 1.

| Level | What's new |
| --- | --- |
| 1. Village | Regular zombies lunge at Leon to grab him, or carry Ashley away |
| 2. Castle | Axe zombies throw axes and swing them up close |
| 3. Boss room | Molotov zombies set the floor on fire |
| Serena | Throws acid that stays on the floor and strikes with long tentacles |

**💡 Some Tips:**

- Ashley follows in Leon's footsteps. One of your own bullets kills her, so check your line of fire.
- If a zombie carries Ashley away, kill him before he leaves the screen.
- Keep walking after you dodge a molotov. Ashley dies if she stands in the fire for half a second.
- Shoot a molotov zombie while he holds the bottle up, and he sets himself on fire.
- Below 40 HP, Leon walks and shoots more slowly. He gets full HP at the start of each level and before Serena.
- Serena's tentacles always hit you if you stand still close to her. Keep your distance and move sideways.

## 🛠️ Libraries

- [Pygame Zero](https://pygame-zero.readthedocs.io/) 1.2.1
- `math` and `random` from Python's standard library

## 🗂️ Project Files

- `__main__.py`: the whole game
- `images/`, `sounds/`, `music/`: the artwork and audio
- `screenshots/`: Includes demo screenshots which can be seen below

## 🏆 Credits

- Game design and playtesting by me.
- Sprites generated with Claude.
- Inspired by Resident Evil 4. This is a fan project and is not connected to Capcom, nor is it a profitable one.

## 🖼️ Demo
### Navigation
![Main Menu](screenshots/homescreen.png)
![Controls](screenshots/controls.png)

### Gameplay
![Gameplay](screenshots/gameplay1.png)
![Gameplay2](screenshots/gameplay2.png)
![Gameplay3](screenshots/gameplay3.png)
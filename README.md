
# Minesweeper

A classic Minesweeper game built with Python and Pygame.

## Features

- Four difficulty levels: Beginner, Easy, Medium and Hard.
- Random mine generation.
- Reveal tiles and place or remove flags.
- Timer and remaining mine counter.
- Animated win and loss effects.
- In-game help menu.


## Screenshots

### Gameplay
![Gameplay](game.png)

### How to Play
![How to Play](how-to-play.png)

### Victory
![Victory](win.png)

### Defeat
![Defeat](lost.png)

## Controls

|          Input          |     Action    |
-------------------------------------------
|       Left click        | Reveal a tile |
|       Right click       | Place/remove a flag |
| Click a revealed number | Reveal neighboring tiles if the correct number of flags is placed |
|           1–4           | Change difficulty |
|            R            | Restart |
|            H            | Show/hide help |
|         Escape          | Close the help menu |

## Requirements

- Python 3
- Pygame

## Installation and execution

Install Pygame:

```bash
pip install pygame
```

Run the game:

```bash
python minesweeper.py
```

## Technologies

- Python
- Pygame

# B3/S23

Conway's Game of Life for the Atari 2600.

Version 1.1, release candidate 3. For NTSC consoles. One or two players.

## 1. What this is

Life is not a game you win. It is a grid of cells that are each alive or dead, and one rule that says which cells are alive in the next moment. You choose the cells to start with. Then you watch.

From that one rule come shapes that sit still, shapes that blink, shapes that walk across the screen, and a few that build other shapes for ever. John Conway devised it in 1970, and people are still finding new things in it.

This cartridge has three games on its menu:

- **96X80**: Life on a fine grid of 7,680 cells, the way most people have seen it on a computer.
- **40X38**: Life on a coarser grid of 1,520 big cells, which runs faster and does not flicker.
- **DUEL**: Red v Blue. Two colours, one board, for two players or for one against the console.

## 2. Why it is called B3/S23

It is the rule, written the way people who study these things write it.

Every cell has eight neighbours: the cells that touch it, corners included. Count the live ones.

- **B3.** A dead cell is **b**orn if exactly **3** of its neighbours are alive.
- **S23.** A live cell **s**urvives if **2** or **3** of its neighbours are alive.

Every other cell is dead in the next generation. A cell with one neighbour or none dies of loneliness, and a cell with four or more dies of crowding.

That is the whole game. Change either number and you get a different world, and nearly all of them are duller than this one.

## 3. What you need

- **An Atari 2600** and a cartridge that can load a ROM file, such as a Harmony. Tell it the cartridge type is **E7**, also called M-Network, if it asks.
- **Or the Stella emulator**, on any computer. If the screen shows a solid block where a grid should be, set the type to E7 in Stella's Game Properties.
- **Or a web browser.** The project's page plays it with nothing to install.

Joysticks: one for Life, two for Red v Blue.

The cartridge is 16K with 2K of memory of its own. It has no processor inside it. Everything is worked out by the console's own 6507.

## 4. The title and its menu

Switch on and the name appears, drawn in live cells. Under it is the menu.

| To do this | Do this |
|---|---|
| Choose a line | Push the joystick up or down |
| Start the game, or open the settings | Press the fire button |

SELECT moves down the menu and RESET starts a game, if you would sooner use the console's switches.

Leave the title alone for about eight seconds and the name comes alive: it runs by the rule, and what was a logo becomes a small universe. Touch anything to bring the title back.

## 5. Life on 96 by 80

The game begins with a pattern already running: the Gosper glider gun, which fires a small walking shape every 30 generations.

The top of the screen shows the pattern's name and the number of generations so far. It is white while the game runs and blue while it is paused.

| Control | While it is paused | While it runs |
|---|---|---|
| Joystick | Move the cursor. Hold it to keep moving | |
| Fire, tapped | Turn the cell under the cursor on or off | Pause |
| Fire, held while you move | Draw | |
| Fire, held still | Run. The cell under the cursor is left as it was | |
| RESET | Run | Pause |
| SELECT | Bring in the next pattern, paused. After the last one, go back to the title | The same |

So the fire button alone will do: tap it to pause, and hold it for a moment to run again.

A pause waits for the generation in hand to finish. On a crowded grid that can take a second.

The cursor is a single blue cell, and it blinks.

**The patterns**, in order:

| Name | What it does |
|---|---|
| GLIDER GUN | Fires a glider every 30 generations |
| ACORN | Seven cells that, on an endless grid, grow for 5,206 generations before settling |
| R-PENTOMINO | Five cells that, on an endless grid, take 1,103 generations to settle |
| SPACESHIPS | Four shapes that walk across the grid |
| OSCILLATORS | Five shapes that repeat |
| DIEHARD | Seven cells that last 130 generations, and then nothing is left |
| INFINITE ROW | One line of cells that, on an endless grid, never stops growing |
| SOUP | A random field, different every time |
| BLANK | An empty grid, for your own drawing |

This grid is not endless. What reaches an edge comes back on the other side, or with walls stops there. So the gun's gliders come round and hit it from behind, and the long-lived patterns meet their own debris. What happens then is yours to find out.

**The picture flickers.** This game draws half of the grid's columns in one frame and the other half in the next, because the console can draw only so much in a frame. The first Life cartridge for the 2600, CommaVid's Video Life of 1981, drew the same grid the same way.

**How fast it runs** depends on how much is alive. A single glider moves at about 12 generations a second, the glider gun at 6, and a grid half full of cells at 1.

## 6. Life on 40 by 38

The same game with bigger cells, across the whole width of the screen. It does not flicker, and it runs at about 6 generations a second whatever is on the grid.

It begins on the acorn, paused, so hold fire or press RESET to set it going.

The controls are the same as on 96 by 80. The cursor here is a blue block the size of a cell, and the count turns blue while the game is paused.

**The patterns**, in order: acorn, R-pentomino, glider gun, three spaceships, pulsar, pentadecathlon, diehard, soup, blank. Then SELECT goes back to the title.

## 7. Red v Blue

DUEL on the menu. Two colours share a board of 16 by 20 cells. Red has the left joystick and blue has the right.

Both colours live by the same rule. When a cell is born, it takes the colour that most of its three parents have. So your cells can give birth to more of yours, or be turned to the other side's use.

**Setting up.** Red's cursor stays in the left half of the board and blue's in the right. Fire places a cell of your colour. Fire on one of your own cells takes it back. You may place up to 10, or the number the settings give. The numbers at the top are red's count, then blue's.

**One player.** Place cells for your own colour and none for the other. When the game starts, the console takes the colour with no cells: it puts down ten of its own and plays against you, with a cursor and drops like yours. Place no cells at all and the console plays both sides, which is worth watching once.

**Running.** RESET starts the game. Now your cursor can go anywhere. Each player has 3 drops, or the number the settings give: press fire to put a new cell of your colour under your cursor. It lands when the generation in hand ends, and only if the cell is empty. Every 32 generations, a player who still has cells earns another drop, up to 9. Your cursor shows only while you have a drop to use.

The bar under the numbers is the time left.

**The end.** After 240 generations, or the number the settings give, the game stops and the whole screen turns the colour of whoever has more cells. Grey is a draw. RESET starts again.

**SELECT is a step back.** During a game it stops for a new setup. With cells on the board it clears them. On an empty board it goes back to the title.

## 8. The settings

SETUP, the last line of the menu, opens a screen of three sliders. Each is a row: its name, its value, and a bar that grows with the value. The lit row is the one you are changing.

| Slider | What it sets | Values |
|---|---|---|
| GEN | How many generations a game runs | `---` for no limit, 100, 200, 300, 500, 800 |
| CELL | Red v Blue: the cells each player may place | 5, 6, 8, 10, 12, 15, 20 |
| DROP | Red v Blue: the drops each player starts with | 0 to 9 |

With GEN at a number, a Life game pauses when it gets there, and RESET runs it on. Red v Blue ends there. With no limit, Life runs until you pause it and Red v Blue lasts 240 generations.

The settings stay as you leave them until you switch off.

**With a joystick:**

| To do this | Do this |
|---|---|
| Choose a row | Push up or down |
| Change its value | Push left or right |
| Go on to the next row | Press fire |
| Go back to the title | Press fire on DONE, or use SELECT or RESET |

**With a paddle**, plugged into the left socket:

| To do this | Do this |
|---|---|
| Change the lit row's value | Turn the dial |
| Go on to the next row | Press the button |
| Go back to the title | Press the button on DONE |

Turn the dial once before you press the button: that is how the console learns a paddle is there. A row you have just moved to keeps its value until you turn the dial again.

In the browser, use the arrow keys. The mouse is not a paddle there.

## 9. The console's switches

| Switch | What it does |
|---|---|
| RESET | Run or pause. In the menu, start the game |
| SELECT | The next pattern. In the menu, the next line |
| Left difficulty | **B:** the grid has no edges, so a shape that leaves one side comes back on the other. **A:** walls, and nothing beyond them |
| Right difficulty | **B:** RESET runs until you pause. **A:** RESET runs one generation and stops. This is for the two Life games |
| TV type | Colour, or black and white |

## 10. Keys

In **Stella**, with its usual settings:

| Console | Key |
|---|---|
| Left joystick and fire | Arrow keys and Space |
| Right joystick and fire | Y, G, H, J and F |
| SELECT, RESET | F1, F2 |
| TV type: colour, black and white | F3, F4 |
| Left difficulty: A, B | F5, F6 |
| Right difficulty: A, B | F7, F8 |

In **the browser**, click the picture first:

| Console | Key |
|---|---|
| Left joystick and fire | Arrow keys or W, A, S, D, and Space |
| Right joystick and fire | I, J, K, L and B |
| RESET, SELECT | R and T, or the buttons under the picture |
| Difficulty and TV type | The boxes under the picture |

## 11. Things to try

- On BLANK, draw three cells in a row and run it. That is the blinker, the smallest shape that repeats.
- Draw a glider: a row of three, one cell above its right end, and one above and to the left of that. Run it and watch it walk.
- Set the left difficulty to A and fire a glider at a wall.
- Run SOUP a few times. It is never the same, and it nearly always settles into the same handful of small shapes.
- Run the GLIDER GUN with GEN at 500, once with the left difficulty at B and once at A, and compare the two grids when they pause.
- In Red v Blue, save a drop for the moment the other colour is about to be born beside yours.

## 12. Known limits

- The 96 by 80 game flickers, as section 5 says.
- A crowded 96 by 80 grid runs at one generation a second.
- The walls look different in each game: a box on 96 by 80, a line above and below on 40 by 38.
- Red v Blue's rules are new and have not been played much. Its numbers may change.
- The console is a simple opponent. It does not plan ahead.
- NTSC only.

## 13. Credits

- **John Horton Conway** devised the Game of Life in 1970. **Martin Gardner** told the world about it in Scientific American that October.
- **Don Woods** made Life into a game for two in 1971 and called it Immigration. Red v Blue uses his rule.
- **CommaVid** put Life on the Atari 2600 first, in 1981, at 96 by 80.
- The author of a Life program for the 2600 written in 2013, whose work this project began by reading.
- **Michael Borck** directed this project and decided what went into it. The code, the tools that check it and this manual were written with generative AI, working under his direction. `docs/history.md` in the project has the full story and `docs/sources.md` says where every claim comes from.

## 14. Licence

The program's source code is under the MIT licence. This manual is under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. The project's `LICENSE` and `LICENSE-DOCS` files have the terms.

Atari is a trademark of its owner, which has no connection with this project.

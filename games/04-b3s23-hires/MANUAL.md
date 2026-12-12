# B3/S23

Conway's Game of Life for the Atari 2600.

Version 1.1, release candidate 6. For NTSC consoles. One or two players.

## 1. What this is

Life is not a game you win. It is a grid of cells that are each alive or dead, and one rule that says which cells are alive in the next moment. You choose the cells to start with. Then you watch.

From that one rule come shapes that sit still, shapes that blink, shapes that walk across the screen, and a few that build other shapes for ever. John Conway devised it in 1970, and people are still finding new things in it.

This cartridge has four games on its menu:

- **96X80**: Life on a fine grid of 7,680 cells, the way most people have seen it on a computer.
- **40X38**: Life on a coarser grid of 1,520 big cells, which runs faster and does not flicker. It can run by five other rules too.
- **DUEL**: Red v Blue. Two colours, one board, for two players or for one against the console.
- **QUAD**: four colours, one board. One or two players, and the console plays every colour that is left.

## 2. Why it is called B3/S23

It is the rule, written the way people who study these things write it.

Every cell has eight neighbours: the cells that touch it, corners included. Count the live ones.

- **B3.** A dead cell is **b**orn if exactly **3** of its neighbours are alive.
- **S23.** A live cell **s**urvives if **2** or **3** of its neighbours are alive.

Every other cell is dead in the next generation. A cell with one neighbour or none dies of loneliness, and a cell with four or more dies of crowding.

That is the whole game. Change either number and you get a different world, and nearly all of them are duller than this one. A few are not, and the 40 by 38 game can run five of them: section 10.

## 3. What you need

- **An Atari 2600** and a cartridge that can load a ROM file, such as a Harmony. Tell it the cartridge type is **E7**, also called M-Network, if it asks.
- **Or the Stella emulator**, on any computer. If the screen shows a solid block where a grid should be, set the type to E7 in Stella's Game Properties.
- **Or a web browser.** The project's page plays it with nothing to install.

Joysticks: one for Life, two for Red v Blue, one or two for QUAD. A second joystick also changes the rule in the 40 by 38 game.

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

**Other rules.** Set RULE on the settings screen to anything but LIFE and this game runs by that rule instead, at about 3 generations a second, with cells of another colour. A second joystick changes the rule while you play. Section 10 has them.

## 7. Red v Blue

DUEL on the menu. Two colours share a board of 16 by 20 cells. Red has the left joystick and blue has the right.

Both colours live by the same rule. When a cell is born, it takes the colour that most of its three parents have. So your cells can give birth to more of yours, or be turned to the other side's use.

**Setting up.** Red's cursor stays in the left half of the board and blue's in the right. Fire places a cell of your colour. Fire on one of your own cells takes it back. You may place up to 10, or the number the settings give. The numbers at the top are red's count, then blue's.

**One player.** Place cells for your own colour and none for the other. When the game starts, the console takes the colour with no cells: it puts down ten of its own and plays against you, with a cursor and drops like yours. Place no cells at all and the console plays both sides, which is worth watching once.

**Running.** RESET starts the game. Now your cursor can go anywhere. Each player has 3 drops, or the number the settings give: press fire to put a new cell of your colour under your cursor. It lands when the generation in hand ends, and only if the cell is empty. Every 32 generations, a player who still has cells earns another drop, up to 9. Your cursor shows only while you have a drop to use.

The bar under the numbers is the time left.

**The end.** After 240 generations, or the number the settings give, the game stops and the whole screen turns the colour of whoever has more cells. Grey is a draw. RESET starts again.

**SELECT is a step back.** During a game it stops for a new setup. With cells on the board it clears them. On an empty board it goes back to the title.

## 8. Four colours

QUAD on the menu. It is Red v Blue with four colours on the same board of 16 by 20 cells. One or two people play, and the console plays every colour that is left.

Each colour has a corner of the board to start from:

| | Left | Right |
|---|---|---|
| **Top** | Red | Blue |
| **Bottom** | Green | Yellow |

**The rule.** All four colours live by B3/S23. A newborn cell takes the colour most of its three parents have. If all three parents are different, two of them come from opposite corners, red and yellow or blue and green. Those two cancel, and the cell takes the third parent's colour.

**Setting up.** Both cursors can go anywhere on the board. A cursor turns the colour of the corner it is in, and fire places a cell of that colour. Fire on a cell of any colour takes it back. Each colour may have up to 10 cells, or the number the settings give.

**Who plays what.** RESET starts the game, and then:

- The left joystick plays red and the right joystick plays blue.
- A colour with no cells is the console's. It gets ten cells in its own corner.
- The console always plays green and yellow. If you placed their cells, the console plays on from where you put them.

So for one player, place red cells and leave the rest. For two, place red and blue. Place nothing and the console plays all four colours.

**Running.** Your cursor can go anywhere. Each colour has 3 drops, or the number the settings give. Press fire to put a new cell of your colour under your cursor. It lands when the generation in hand ends, and only if the cell is empty. Every 32 generations, a colour that still has cells earns another drop, up to 9. Your cursor shows only while you have a drop to use. The console's colours drop cells too, and show no cursor.

**The screen.** The four bars at the top are the four colours' cells: red, blue, green, yellow, a step of bar for every four cells. They are empty while you set up, and fill when the first generation ends. The white bar under them is the time left. On the board each cell is two thin stripes of its colour.

**The end.** After 240 generations, or the number the settings give, the game stops and the screen turns the colour that has most cells. Grey means two colours share the lead. RESET clears the board for a new game.

SELECT is a step back, as in Red v Blue. With the left difficulty at A the board has walls.

This game runs at about 3 generations a second, half the speed of Red v Blue, so 240 generations take a minute and a half.

## 9. The settings

SETUP, the last line of the menu, opens a screen of six sliders. Each is a row: its name, its value, and a bar that grows with the value. The lit row is the one you are changing.

| Slider | What it sets | Values |
|---|---|---|
| GEN | How many generations a game runs | `---` for no limit, 100, 200, 300, 500, 800 |
| CELL | Red v Blue and QUAD: the cells each colour may place | 5, 6, 8, 10, 12, 15, 20 |
| DROP | Red v Blue and QUAD: the drops each colour starts with | 0 to 9 |
| RULE | The 40 by 38 game's rule. The row shows the rule's name and nothing else | LIFE, MAZE, CITIES, CORAL, NIGHT, SEEDS. Section 10 has them |
| SWAP | Whether the second joystick changes the rule in the 40 by 38 game | `--` for no, ON |
| HUE | The colour of the two Life games: by the rule, or a new colour every so many generations | `---` for by the rule, 100, 500, 1K for 1,000 |

With GEN at a number, a Life game pauses when it gets there, and RESET runs it on. Red v Blue and QUAD end there. With no limit, Life runs until you pause it and the other two last 240 generations.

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

## 10. Other rules

Life is one of a family. Every rule in the family counts the same eight neighbours. They differ only in which counts give birth and which let a cell survive, and they are written the same way as Life's, B for born and S for survives.

RULE, the fourth row of the settings, chooses the rule the 40 by 38 game runs by. Each rule gives the cells a colour of its own, so you can see which one is running.

| On the screen | Its name | Rule | Cells | What to look for |
|---|---|---|---|---|
| LIFE | Life | B3/S23 | Green | Conway's own, and the rest of this manual |
| MAZE | Maze | B3/S12345 | Yellow | Grows into a maze of walls and corridors, then stands still |
| CITIES | Walled Cities | B45678/S2345 | Orange | A random field gathers into solid blocks with walls round them, and they keep shifting |
| CORAL | Coral | B3/S45678 | Pink | A random field thins out. Then a few clumps grow slowly into a crust that covers most of the grid |
| NIGHT | Day & Night | B3678/S34678 | Violet | Dead cells among live ones behave the way live cells behave among dead ones. A random field splits into land and sea |
| SEEDS | Seeds | B2/S | Cyan | Every live cell dies straight away, and still nearly everything explodes |

The patterns were drawn for Life, so under another rule they do something else. Most of the small ones die or stop at once under CITIES, CORAL and NIGHT, which want SOUP or a big drawing to get going.

These rules are worked out a slower way than Life, and run at about 3 generations a second where Life runs at 6. The 96 by 80 game and the colour games always run by Life: section 16 says why.

RULE stays as you leave it until you switch off, like the other settings. The title's logo always comes alive by Life.

**Changing the rule as it runs.** With SWAP at ON, which is how it starts, plug in a second joystick. In the 40 by 38 game, push it left or right to go to the rule before or after, running or paused. The cells change colour at once and the grid stays as it is. A generation already being worked out is finished by the old rule, and the new one takes over from the next. RULE on the settings screen follows your change. With SWAP at `--` the second joystick does nothing here.

**Colour by generations.** HUE at 100, 500 or 1K gives both Life games a new colour every 100, 500 or 1,000 generations, so you can see how long a pattern has been going. On 40 by 38 there are sixteen steps: the cells take eight colours on black, then they turn black and the background takes the same eight, and round again. At 100 a step lasts about 16 seconds under Life. On 96 by 80 the cells take the eight colours and stay on black, because that game flickers: a live cell is only lit every other frame, and black cells on colour would show only half as dark as they should. With HUE set this way the colour no longer tells you the rule. In black and white the cells are always white on black.


## 11. The console's switches

| Switch | What it does |
|---|---|
| RESET | Run or pause. In the menu, start the game |
| SELECT | The next pattern. In the menu, the next line |
| Left difficulty | **B:** the grid has no edges, so a shape that leaves one side comes back on the other. **A:** walls, and nothing beyond them |
| Right difficulty | **B:** RESET runs until you pause. **A:** RESET runs one generation and stops. This is for the two Life games |
| TV type | Colour, or black and white |

## 12. Keys

In **Stella**, with its usual settings:

| Console | Key |
|---|---|
| Left joystick and fire | Arrow keys and Space |
| Right joystick and fire | Y, G, H, J and F. G and J change the rule in the 40 by 38 game |
| SELECT, RESET | F1, F2 |
| TV type: colour, black and white | F3, F4 |
| Left difficulty: A, B | F5, F6 |
| Right difficulty: A, B | F7, F8 |

In **the browser**, click the picture first:

| Console | Key |
|---|---|
| Left joystick and fire | Arrow keys or W, A, S, D, and Space |
| Right joystick and fire | I, J, K, L and B. J and L change the rule in the 40 by 38 game |
| RESET, SELECT | R and T, or the buttons under the picture |
| Difficulty and TV type | The boxes under the picture |

## 13. Things to try

- On BLANK, draw three cells in a row and run it. That is the blinker, the smallest shape that repeats.
- Draw a glider: a row of three, one cell above its right end, and one above and to the left of that. Run it and watch it walk.
- Set the left difficulty to A and fire a glider at a wall.
- Run SOUP a few times. It is never the same, and it nearly always settles into the same handful of small shapes.
- Run the GLIDER GUN with GEN at 500, once with the left difficulty at B and once at A, and compare the two grids when they pause.
- In Red v Blue, save a drop for the moment the other colour is about to be born beside yours.
- In QUAD, place nothing and press RESET. Four consoles play each other, and you can pick a colour to cheer for.
- Set RULE to MAZE. On BLANK, draw a T of four cells and run it. It grows a maze for over a hundred generations, then stands still.
- Set RULE to SEEDS. On BLANK, draw two cells side by side and run it. Two cells are enough to set the whole grid alight.
- Set RULE to NIGHT and run SOUP. Then run it again with the TV type at black and white, and see whether you can tell which side is alive.
- With a second joystick: grow a maze under MAZE, then step to LIFE and watch it fall apart. Or let SOUP settle under LIFE, then step to SEEDS.
- Set HUE to 100 and leave the glider gun running on 40 by 38. Count the colours.

## 14. Known limits

- The 96 by 80 game flickers, as section 5 says.
- A crowded 96 by 80 grid runs at one generation a second.
- The walls look different in each game: a box on 96 by 80, a line above and below on 40 by 38.
- Red v Blue's rules are new and have not been played much. Its numbers may change.
- The console is a simple opponent. It does not plan ahead.
- QUAD works out each generation in two passes, and between them the board shows only the cells that live on. So newborn cells appear a moment after the rest.
- QUAD shows no count of cells while you set up. When fire places nothing, that colour has all the cells it may have.
- QUAD is new and has hardly been played. Its numbers may change.
- The other rules are on the 40 by 38 game only, and run at half its speed.
- With HUE on black cells, the 40 by 38 game's walls are black too, so the edge of the colour is the wall.
- NTSC only.

## 15. A short history of Life

**1970.** John Horton Conway, a British mathematician, devised the game. The world heard of it that October, when Martin Gardner wrote it up in his column in Scientific American.

**The fifty-dollar question.** Conway guessed that no pattern could grow for ever, and offered fifty dollars to the first person to prove him right or wrong before the year was out. He was wrong. The pattern that settled it is the Gosper glider gun, which makes its first glider on the 15th generation and another every 30 after. It is the first thing you see when you start the 96 by 80 game.

**Methuselahs.** That is the name for a small pattern that takes a long time to settle. The first one found was the R-pentomino: five cells, 1,103 generations. It is on this cartridge too, with the acorn, which has seven cells and runs nearly five times as long.

**1971.** Don Woods made Life into a game for two and called it Immigration. Cells come in two colours, and a newborn takes the colour most of its parents have. Red v Blue is that game.

**1981 or 1982.** CommaVid put Life on the Atari 2600. Video Life was sold by mail order, and only to people who already owned the company's programming cartridge. Fewer than 20 are said to have been made. A write-up from 2001 called it "probably the rarest Atari 2600 game ever made". It drew 96 by 80 cells with flicker, in 2K of program and 1K of memory. Our 96 by 80 game draws the same grid the same way, and that is no accident: we measured how it did it.

**2015.** On the AtariAge forum, ZackAttack showed Life at 160 by 192, the whole screen, by having the cartridge push picture data to the console's video chip itself. In the same thread he proposed a Life for a plain 4K cartridge, eleven years before this project built one.

**2017 to 2019.** Brian Shea wrote life2600 in batari Basic and put the source on GitHub.

**2026.** This cartridge. It began with a reading of a Life for the 2600 that someone else wrote in 2013.

`docs/history.md` in the project has the long version, with the people quoted in their own words, and says which of these dates and numbers are uncertain.

## 16. Design notes

What we chose, and what each choice cost. `docs/decisions.md` in the project has every decision and its reason.

**No processor in the cartridge.** A modern 2600 cartridge can carry a chip far faster than the console, do all the work there, and hand the console a finished picture. This one carries 16K of program and 2K of memory and nothing that thinks. The console's own 6507 works out every generation. That was the point, and every corner cut below follows from it.

**7,680 cells, at the price of flicker.** The console cannot put 96 separate dots on one line. It can put six blocks of eight, with gaps between them. So the 96 by 80 game draws half of the columns in one frame and the gaps in the next, and every cell is lit thirty times a second where a steady picture would light it sixty. The other way to do it is fewer, bigger cells and a steady picture. That is the 40 by 38 game. We built both and left the choice to you.

**A grid with edges.** Life is meant for a plane with no end. Ours stops, so what leaves one side comes back on the other, or meets a wall. The acorn and the R-pentomino never get the room their famous numbers assume.

**Each generation comes down the screen.** The cartridge changes the grid where it stands, with no second copy to work on. On a busy grid you can watch the new generation arrive from the top.

**Speed that follows the pattern.** Drawing the picture takes about three quarters of the console's time, and Life gets the rest. The 96 by 80 engine spends that only on rows where something is alive or next to something alive. So one glider runs at 12 generations a second and a grid half full of cells at 1.

**Stripes.** The console's playfield has one colour at a time, and there is no time to change it part way along a line. So Red v Blue draws red cells on one line and blue on the next, and QUAD gives each of its four colours a line in turn. The stripes are what the limit looks like. We came to like them.

**A small board for the colour games.** Red v Blue was first built for a plain 4K cartridge, where the whole board had to fit in the console's 128 bytes of memory. That is why it is 16 by 20. This cartridge has memory for a bigger one, and a bigger one is not built yet.

**Four colours at half speed.** QUAD treats a colour as two yes-or-no questions and runs Red v Blue's engine once for each. That let it fit in the room the other games had left over, which came to 17 spare bytes in the two tightest places. The cost is half the speed, and newborn cells that show a moment late.

**Other rules on one grid only.** None of the engines counts neighbours the way you would by hand. Each works on eight cells at once with logic that asks two questions: is the count three, and is it four? That is all Life needs, and it is fast. Another rule needs more of the count, so the 40 by 38 game has a second engine that works it out, at half the speed, in the last room of its part of the cartridge: 2 bytes are left. The 96 by 80 engine lives in a part with 20 bytes free. And Red v Blue and QUAD give a newborn the colour most of its three parents have, which means nothing under a rule where a cell can be born with five parents. HighLife, B36/S23, would have been a sixth rule. On a grid this small it looks almost exactly like Life, and there was no room for it.

**Two joysticks, two people.** The console has two joystick ports, so two people play and the console takes the other colours in QUAD. Four people would need paddles, which plug in two to a port. That game is not built.

**A simple opponent.** The console looks at one cell every fourth frame and asks whether a drop there would live. It never looks ahead. Anything cleverer would take time from the game itself.

**Short names.** The menu's lettering is six characters wide and no more. So the menu says 96X80 and DUEL where a newer game would use a sentence.

**Sound from the grid.** One voice, one note a generation, from a scale of eight. The colour games pick the note by how many cells are alive, and the 96 by 80 game by how many rows had work to do. A grid that settles into a loop plays a tune that loops with it.

**NTSC only.** Every frame is counted out for an NTSC television: 262 lines, sixty times a second. A PAL version would need the count done again.

**Checked by machine, played by few.** Some 4,200 generations across the four games and the other rules have been compared, cell by cell, with the same rule worked out on a modern computer, and over 100,000 frames of random play have been checked line by line. Michael has played it in Stella, in the browser and on a real Atari 2600 from a Harmony cartridge, but very few other people have sat down and played it. If something feels wrong, it probably is, and we would like to hear.

## 17. Credits

- **John Horton Conway** devised the Game of Life in 1970. **Martin Gardner** told the world about it in Scientific American that October.
- **Don Woods** made Life into a game for two in 1971 and called it Immigration. Red v Blue uses his rule, and QUAD uses it twice over.
- **CommaVid** put Life on the Atari 2600 first, in 1981, at 96 by 80.
- Maze, Walled Cities, Coral, Day & Night and Seeds were found and named by other people who explored the family of rules Life belongs to. `docs/sources.md` says where we found them.
- The author of a Life program for the 2600 written in 2013, whose work this project began by reading.
- **Michael Borck** directed this project and decided what went into it. The code, the tools that check it and this manual were written with generative AI, working under his direction. `docs/history.md` in the project has the full story and `docs/sources.md` says where every claim comes from.

## 18. Licence

The program's source code is under the MIT licence. This manual is under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. The project's `LICENSE` and `LICENSE-DOCS` files have the terms.

Atari is a trademark of its owner, which has no connection with this project.

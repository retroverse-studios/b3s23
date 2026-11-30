# Decision log

The live record of what is settled and what is not. Add to it. Do not rewrite history in it.

"Accepted" means Michael chose it. "Proposed" means the docs assume it and he has not yet said yes. "Open" means nobody has chosen.

## 1. A plain 4K cartridge first

**Status:** Accepted, 2026-11-28. "4k is the right call."

One player, 32 by 18, 4,096 bytes of ROM, the console's own 128 bytes of RAM, no extra chip. The evidence is in `01-feasibility-review.md`, section 5.

## 2. No cartridge per era

**Status:** Accepted, 2026-11-28, by accepting decision 1 in reply to the review's section 7.

The concept asked for 2K or 4K, then 8K, 16K or 32K, then ARM. For Life, ROM size changes nothing, so that ladder is dropped. Later cartridges are chosen by what they can do that the last one could not.

## 3. The edges can wrap or be walls

**Status:** Accepted, 2026-11-28. Both engines do it and both ways are tested.

**Proposed:** the left difficulty switch chooses, with B for wrapping. It could be a game variation instead. Open.

## 4. Red against blue has a setup and drops

**Status:** Accepted in outline, 2026-11-28.

Each player places cells before the run. During the run each can drop more. Drops are limited. A player whose colour is still alive after a set number of generations earns another.

**Open:** how many cells to place, how many drops to start with, how many generations earn one, and how the game ends.

## 5. Red against blue runs on a plain console

**Status:** Proposed, 2026-11-28. Michael asked whether it was possible. It is, on a board of 16 by 20, and the review's section 5 has the measurements.

**Open:** whether it shares the first cartridge or gets its own, and whether a Superchip version with 32 by 18 is wanted as well.

## 6. Flicker is acceptable at 96 pixels

**Status:** Accepted, 2026-11-28.

A 96-pixel mode lights each half of the grid every other frame. It needs more than a kilobyte of RAM in the cartridge, so it belongs to a later cartridge. Nothing is planned yet.

**Noted 2026-11-28.** Video Life drew 96 by 80 this way in 1981 or 1982, in 960 bytes. `history.md` has the measurement.

## 7. The name

**Status:** Open. Michael is leaning toward B3/S23 or Second Generation, and set Methuselah aside because other games use it. The review's section 8 compares them.

**Changed 2026-11-28.** Accepted: B3/S23. "Lets go b3s23 for the name." The repository is `b3s23`, because a slash cannot go in a repository name.

## 8. Commit and push when the name is chosen

**Status:** Accepted, 2026-11-28. The repository is initialised and staged, with no commits.

**Open:** which GitHub account or organisation, public or private, and whether `docs/reference/life-2013` goes into a public repository before its author is known. Decide the last one before the first commit, because a file is hard to take out of history once it is pushed.

**Changed 2026-11-28.** Michael said "Please commit and push" before choosing a name. The repository went to `retroverse-studios/game-of-life`, the organisation his other projects use, under the working title. It is private, because the 2013 author is not yet known and Michael had not answered the question about republishing. Making it public and renaming it are one command each. Both wait for his word.

**Changed again 2026-11-28.** Michael chose: public, in Retroverse Studios, named `b3s23`, without the 2013 program. Taking a file out in a new commit leaves it readable in the old ones, and a repository keeps commits that a forced push has replaced. So `retroverse-studios/b3s23` was started fresh, with one first commit. The 2013 files are in no commit of it. The earlier private repository still holds them.

## 9. The 2013 program is credited as the inspiration

**Status:** Proposed, 2026-11-28. Michael asked whether the new work is different enough to say so. The review's section 2 says it is, on two conditions: the cartridge gets its own kernel, patterns and title, and the credit names the author.

**Open:** the author's name. Michael is tracing it.

**Changed 2026-11-28.** Accepted, with decision 12. "If we share no code then we are safe."

**Noted 2026-11-28.** The author is very probably RevEng, of the AtariAge forum. `history.md` has the evidence. Michael is to confirm it with him, and to ask how he wants to be credited, before the credit names him as the author outright.

**Changed 2026-11-28.** Michael approved publishing the name as "very probably", before RevEng has confirmed it. With a name attached, the docs no longer claim a speed advantage over his program. Its speed as read from the source stays in the review's section 2, marked as untimed.

## 10. Every source is written down

**Status:** Accepted, 2026-11-28.

`sources.md` lists each source and says whether the page was read or only seen as a search extract. A new claim in the docs gets a line there.

## 11. A history file

**Status:** Accepted, 2026-11-28. "Worth having a history file."

`history.md` tells where Life came from, who put it on the 2600 before, and what this project owes each of them. It also lists what is uncertain, including two claims in a summary Michael found that no page confirms.

## 12. The 2013 program stays out of the repository

**Status:** Accepted, 2026-11-28. "Lets remove the 2013 code for the repo."

It is someone else's work and its author is not yet known. Michael's copy sits in a `private/` folder that git ignores, with the web pages he saved as PDFs. The docs still describe the program and compare the new engines with it. They say that nobody else can check those figures yet.

If the author is found and agrees, it can come back.

**Changed 2026-11-28.** "Don't keep the provenance in the public repo, rather a separate private repo." The 2013 program, the saved pages and a log of where each thing came from now live in a private repository of their own. There is no `private/` folder beside this one any more.

## 13. Public, under the MIT licence

**Status:** Accepted, 2026-11-28. "I would like the game to be Public MIT license."

`LICENSE` is the MIT licence, and it covers the docs as well as the code. Stella's Evolution has a second licence for its story and manuals. This project has neither yet. Open: whether a manual, when there is one, gets the same treatment.

## 14. Unannounced projects are not named here

**Status:** Proposed, 2026-11-28.

Some of Michael's other Atari work is not public. This repository does not name it or link to it. Stella's Evolution is public and is named.

## 15. Build the first cartridge in the order the review proposed

**Status:** Accepted, 2026-11-28. "Lets build the game, in order recommended."

Done the same day, in `games/01-b3s23`: the kernel, then the engine running in the gaps, then the cursor and controls, then patterns, edges and sound. Its `SPEC.md` describes it as built, and every check in it passes.

## 16. The controls

**Status:** Proposed, 2026-11-28. Michael played it in Stella the same day, placed cells and ran them, and reported "Working well." He has not said yes to the controls as such.

Joystick and fire edit. RESET runs and pauses, SELECT steps through the patterns. The left difficulty switch chooses walls, as decision 3 proposed. The right difficulty switch at A makes RESET run one generation, which is how the cartridge steps without a second button.

## 17. A reflected playfield, with PF2 written on cycle 48

**Status:** Proposed, 2026-11-28.

The engine's byte order was chosen for a reflected playfield, and a reflected playfield can show different halves only if the right PF2 lands on exactly cycle 48. The 2013 program does the same. Gate 5 checks the cycle on every line, and a test card in Gopher2600 shows all 576 cells where they belong. A real console has not been tried, and it should be before a release.

## 18. The picture is on from line 52 to 228

**Status:** Proposed, 2026-11-28.

The status strip and the grid need 177 lines. The other 85 lines of the frame run the engine, which gives 12.8 generations a second. The frame is 262 lines like any other. Televisions see black in the extra blank lines.

## 19. Red v Blue next, and resolution options after

**Status:** Accepted, 2026-11-28. Michael chose "Red v Blue first" when asked whether chunky resolutions in cartridge 1, a fine-grid cartridge or Red v Blue should come next. He had expected selectable resolutions from the start; the review had proposed resolution as a difference between cartridges, and that was not flagged clearly enough. Resolution options remain wanted.

## 20. Red v Blue is its own plain 4K cartridge

**Status:** Proposed, 2026-11-28. Settles decision 5's open question.

`games/02-red-v-blue`. Its engine, kernel and two-player controls would not fit beside cartridge 1's in one 4K ROM.

## 21. The duel's rules

**Status:** Proposed, 2026-11-28. Fills in decision 4.

10 cells each to set up, each player in their own half. 3 drops to start the run. A drop lands at the end of the generation it was asked for, on an empty cell, anywhere. One more drop every 32 generations for a player with cells, up to 9. 240 generations, then the bigger population wins. Every number is a constant in `src/main.asm`, waiting for players.

## 22. Big cells in cartridge 1, chosen by pattern

**Status:** Proposed, 2026-11-28. Michael asked for resolution options and chose Red v Blue first; this follows it.

A 16 by 9 grid of big cells, 8 pixels by 18 lines, beside the 32 by 18 one in the same 4K cartridge. SELECT steps through the small-cell patterns and then the big-cell ones, so the resolution comes with the pattern and no new control is needed. Big cells run at 15 generations a second, held there on purpose. Finer grids still need a cartridge with extra RAM.

## 23. One binary, on 8K with a Superchip

**Status:** Accepted, 2026-11-28.

Michael wants one "wow" binary, with the highest resolution the hardware allows, a title, Red v Blue, and perhaps four players. He ranks plain 4K first, then 8K or a Superchip, and ARM last, as "cheating a bit". Flicker is acceptable. Plain 4K cannot hold all of that, so he chose 8K with a Superchip, Atari's own RAM chip of 1983. The plain 4K cartridges stay as they are.

Built so far, in `games/03-b3s23-sc`: the title and Life on 40 by 38.

## 24. Joysticks first, paddles for four players

**Status:** Proposed, 2026-11-28. Michael asked for the pros and cons and then said go.

Life and Red v Blue on joysticks. A four-colour game, QuadLife, for four players on two pairs of paddles, which need no adaptor. The paddle as an optional fast cursor for Life.

## 25. The title is the logo in live cells

**Status:** Proposed, 2026-11-28.

The title screen draws B3/S23 on the grid itself. Left alone it comes alive and runs by the rule, then returns. It costs one pattern and no extra kernel.

## 26. High resolution, on a 16K cartridge with 2K of RAM

**Status:** Accepted, 2026-11-28. "I want high res and red v blue (and eventually four player), do in whatever order you think is best."

Michael asked how Video Life managed 96 by 80. The answer was RAM: its cartridge carried 1K, eight times a Superchip. So the one binary moves again, to M-Network's E7 format of 1983: 16K of ROM, 2K of RAM, no processor. That replaces decision 23's Superchip as the home of the one binary.

He also said the back and forth over formats felt like banging his head against a wall. From here the order is settled, and the choices inside it are made without asking:

1. High-resolution Life. The display and engine are built, in `games/04-b3s23-hires`.
2. Its controls, patterns, count and sound.
3. The title and the fast 40 by 38 game, moved in from cartridge 3.
4. Red v Blue.
5. Four players on paddles.

Cartridges 1 to 3 stay as they are, as the steps that led here.

## 27. How the high-resolution game plays

**Status:** Accepted, 2026-11-28, under decision 26. Michael has not played it yet, and any of this can change when he has.

Built in `games/04-b3s23-hires`. Its `SPEC.md` has the detail.

- **The controls are cartridge 1's.** Joystick, fire, RESET, SELECT and the three switches do what they did there.
- **It starts running**, on the glider gun, so that the first thing anyone sees is Life. SELECT brings a pattern in paused.
- **A pause waits for the generation to finish.** The grid is updated in place, so a grid stopped half way is not a generation.
- **The cursor is one cell**, drawn with the ball in its own colour, and blinks. It wraps at the edges.
- **The status line** has the pattern's name and the generation count, in letters 3 pixels wide. It is drawn the way the grid is, so it flickers as the grid does and needs no kernel of its own design.
- **Walls are a box** round the grid, in the cursor's colour, because the ball and the playfield share one.
- **Nine patterns.** The grid has room for a row of 39 cells that grows without end, and for five oscillators at once. Soup fills the middle and not the whole grid, so that it runs at more than one generation a second.
- **The note** for each generation takes its pitch from how many rows had work in them. That number costs nothing to keep. A count of live cells would cost engine time.
- **The engine's work stops and restarts between bytes.** Units of a fixed size left about a fifth of the engine's time idle.

The picture has 14 more lines than the display-only build, for the status line and the walls. That costs the engine about a seventh of its time, and the last point wins most of it back: the glider gun runs at 5.0 generations a second where the display-only build ran it at 4.9, and a full random field at 1.0 where it was 1.2.

## 28. The title, its menu, and the way between the games

**Status:** Accepted, 2026-11-29, under decision 26. Michael has not seen it yet, and any of this can change when he has.

Step 3 of decision 26, built in `games/04-b3s23-hires`.

- **The console starts on the title**, which is decision 25's logo in live cells. That replaces decision 27's start on the glider gun. The 96 by 80 game still begins on the gun, running, when it is chosen.
- **The menu names a game by its grid:** 96X80, then 40X38. The grid is what differs between them, and six characters is what the strip holds. SELECT steps through the menu. Fire or RESET starts the game it shows.
- **96X80 is first**, because it is the one Michael asked for.
- **SELECT after a game's last pattern returns to the title.** Cartridge 3 did that, and it needs no new control.
- **The two games are two programs in one cartridge.** Each keeps its own frame, kernel and engine, and the console's RAM is cleared on the way between them. Cartridge 3's code moved in nearly unchanged and its checks came with it. One program with two modes would have had to fit both sets of variables into 128 bytes.
- **The 40 by 38 grid is in one block of RAM.** Cartridge 3 split it between the Superchip and the console because neither held 190 bytes. A RAM page here holds all of it, so the engine has one copy of its code where cartridge 3 had two.

## 29. What goes out

**Status:** Proposed, 2026-11-29. Michael asked whether the four cartridges are prototypes, and whether they end as one game or as a series by size: 1K, 2K, 4K, 8K, 8K with a Superchip.

- **One binary is still the aim**, as decisions 23 and 26 say. It is cartridge 4.
- **Cartridge 1 goes out beside it, as it is.** It is a whole game in a plain 4K cartridge, which is the kind Michael ranks first.
- **Cartridges 2 and 3 stay in the repository** as the steps they were. Their games move into cartridge 4.
- **No series by ROM size.** Decision 2 already found that ROM size changes nothing for Life. What limits the grid is RAM, and the repository already has that ladder: 128 bytes gives 576 cells, 256 bytes gives 1,520, and 2K gives 7,680.

## 30. The menu is a list, worked with the joystick

**Status:** Accepted, 2026-11-29. Michael, on seeing decision 28's title: "I was hoping to make it like a modern game where there's some menu and I move up and down to select the game."

Decision 28 had one name on a strip above the logo, changed with SELECT. Now the logo is at the top of the screen and the games are listed under it, one to a line. The stick moves the choice up and down, and fire or RESET starts it. SELECT still moves the choice down, as a console's player expects.

- **The chosen line is brighter and has an arrow.** Either alone could be missed on a poor picture.
- **The list goes round at both ends**, and a held stick moves one line.
- **Red v Blue and the four-player game will be lines on the list**, DUEL and QUAD. The screen has room for four lines.
- **The logo sits where the whole grid would draw it**, so when it comes alive the menu goes and nothing else moves.

## 31. Red v Blue moves in as it is

**Status:** Accepted, 2026-11-29, under decision 26. Step 4 of its order.

- **It is cartridge 2's game, unchanged**, as the DUEL line on the menu: a 16 by 20 board, decision 21's rules, the same kernel and engine. Its checks came with it. It is a third program in the cartridge, as decision 28 made the 40 by 38 game a second.
- **Its board is in a RAM page.** In cartridge 2 it took 84 of the console's 128 bytes. Here those bytes are needed for what the programs share.
- **A bigger board comes later.** This cartridge has the RAM for one. But the rules have never been played, and a board is easier to change than a game nobody has tried. So the duel goes in first at the size that is already proven.
- **SELECT is a step back:** from a game to a new setup, from a setup with cells to an empty board, from an empty board to the title. In cartridge 2 SELECT only started again. Here it also has to be the way out.
- **The title remembers the game just left**, and puts its arrow there.

## 32. A setting for the number of generations, on the menu

**Status:** Accepted, 2026-11-29. Michael, after playing in Stella: "Is there a setting where we can set the number of generations for each version of the game?" There was not.

- **It is the menu's last line**, changed with the stick pushed left or right, or with fire. One setting serves every game. A setting for each game would be three more lines and little gain.
- **The values are no limit, 100, 200, 500 and 1,000.** They are first guesses.
- **In the Life games the run pauses at the number** and RESET runs it on. That makes it a way to see a pattern at a known generation.
- **Red v Blue ends at the number.** With no limit it keeps decision 21's 240, because a duel with no end has no winner.
- **It is kept from game to game** until the console is switched off. It is the one byte of the console's RAM that a move between programs does not clear.

## 33. Red v Blue keeps its stripes

**Status:** Accepted, 2026-11-29. Michael, after playing: "I actually like the striped version of the red v blue blocks."

Cartridge 2's spec listed the stripes as a flaw, because they halve the brightness. They are now the look of the game, and a bigger board is to keep them.

## 34. The first release has three games

**Status:** Accepted, 2026-11-29, by publishing it: "Let's push so the game is technically live." Michael, after playing: "This is feeling close", and then "any other feature needed?"

Release candidate 1 is what is built: the title and its menu, Life on 96 by 80, Life on 40 by 38, Red v Blue, and the setting. Nothing more is needed for a first release. The four-player game on paddles, decision 26's last step, becomes the next version. It is the only part with no code yet, and nothing else waits on it.

The ROM in `downloads/` is named `b3s23-v1.0-rc1.bin`. The plain 4K cartridge goes out beside it, as decision 29 proposed.

## 35. Two licences

**Status:** Accepted, 2026-11-29. Michael asked: "Is MIT good for the code, and CC-BY-NC for the manual etc.?" Told that MIT lets anyone sell the ROM so long as his copyright notice stays with it, he said "No one is really going to sell the ROM" and had it pushed.

- **MIT for the source code, the tools and the ROMs**, as decision 13 already has it.
- **CC BY-NC-SA 4.0 for the manual, the documents and the landing page**, in `LICENSE-DOCS`. It is the licence Stella's Evolution uses for its written content, share-alike included.
- The documents were published under MIT until now. Those versions stay under MIT. The new licence covers them from 2026-11-29 on.
- The non-commercial term covers the writing and the pictures only. It does not stop anyone selling the ROM, because the code that makes the ROM is MIT. If that is to be stopped, the code needs a different licence, and that is a bigger decision than this one.

## 36. A landing page with the game playing in it

**Status:** Accepted, 2026-11-29. Michael asked for a landing page where the ROM can be downloaded, the game played in the browser, and the source downloaded. He said "push" and then "turn on the page" the same day. It is at <https://retroverse-studios.github.io/b3s23/>.

- **`index.html` at the top of the repository**, for GitHub Pages, as Stella's Evolution has it. It keeps that page's look.
- **The player is Stellerator**, from the 6502.ts project, MIT, copied unchanged into `play/`. It recognises the cartridge by itself and blends frames, which softens the 96 by 80 game's flicker.
- **Javatari was tried first and set aside.** It is AGPL, and its M-Network cartridge never switches the 1K of RAM back out once it is switched in, so this ROM shows a black screen in it.
- **The player is a page of its own**, `play/index.html`, shown in a frame. Keys pressed in it do not scroll the landing page, and `shared/tools/check_page.py` can test it alone.
- **`downloads/` holds copies of the built ROMs.** `.gitignore` still keeps `build/` out, so these two files are the only ROMs in the repository, and they are this project's own.

## 37. Fire held still runs the game

**Status:** Accepted, 2026-11-29. Michael, playing in the browser an hour after release candidate 1 went up: "I can pause the game but having trouble resuming the game. Suggestions?"

Fire paused a running game. Once paused, fire turned cells on and off, so only the RESET switch could run it again, and in the browser that was Shift+Enter. A player with a joystick in hand could stop the game and not start it.

- **In both Life games, fire held still for 40 frames runs the game.** The press flips the cell under the cursor as before, and when the hold runs the game that cell is put back as it was. A tap still flips a cell. Fire held while the stick is pushed still draws.
- **A hold counts only from a press made in edit mode.** Fire still held from the press that paused does not run the game again.
- **RESET still runs and pauses.**
- **In the browser player, R is RESET and T is SELECT**, and the button says "RESET: run or pause".
- **This is release candidate 2.** The ROM in `downloads/` is `b3s23-v1.0-rc2.bin`, and rc1's file is gone from the page.

Red v Blue is not changed: its fire places cells and makes drops, and RESET starts it.

## 38. Version 1.0, and what comes after it

**Status:** Accepted, 2026-11-29. Asked whether the game was done, and told it was once he had played it, Michael said: "Done. Let's continue."

Release candidate 2 is version 1.0, unchanged: `downloads/b3s23-v1.0.bin`. Work goes on towards 1.1, and the page offers the newest build beside 1.0.

He chose what 1.1 is to have, from a list of suggestions:

1. **A computer opponent for Red v Blue.** Decision 39.
2. **A bigger Red v Blue board**, as a setting.
3. **One look and sound across the three games.**
4. **Faster sparse patterns on 96 by 80.**
5. **Paddles.** "So few paddle games, I feel it is under-explored. Would love some settings to be sliders that the paddle controls, a button to jump between options, sliders to set." So: a settings screen worked with a paddle's dial and button as well as with a joystick, the paddle as a fast cursor, and the four-player game on four paddles.

The order is mine: the opponent first, because it changes what one person can play today.

## 39. The console plays a colour nobody set up

**Status:** Accepted in outline by decision 38. The details are proposals.

- **No menu line and no switch.** In Red v Blue, a colour that has placed no cells when RESET starts the game is played by the console. Put cells down for red only and you play the console. Put none down and the console plays itself. Two players who both place cells get the game as it was.
- **It starts with ten cells**, one of four sets, somewhere in its own half: an R-pentomino and a glider, an acorn and a blinker, two R-pentominoes, or two gliders aimed at the middle.
- **It uses its drops the way a player does.** Its cursor moves a cell at a time to a place it has chosen, and the drop lands at the end of the generation.
- **How it chooses:** it looks at one empty cell, picked at random, every fourth frame. It wants a cell with 2 or 3 neighbours, so that the drop lives, at least one of them its own and at least one the other colour's, so that the drop fights. After 24 cells with no luck it takes any cell with 2 or 3 neighbours.
- **It is a simple opponent, and meant to be.** It does not look ahead. Console against console, each side makes 4 to 9 drops in a game of 240 generations and either may win.

## 40. One look and sound

**Status:** Accepted in outline by decision 38: "Agree, one look and sound across all the three games." The details are proposals.

The three games were built as three cartridges and differed where nothing made them. Now:

- **One scale.** A generation's note is one of the same eight in every game, at the same loudness, fading at the same rate. The 96 by 80 game picks its note by how many rows had work, and the other two by how many cells are alive.
- **One click** for a cell flipped or placed, and **one sound** for a new pattern.
- **One cursor colour**, blue, in both Life games. Red v Blue keeps a cursor in each player's colour.
- **Paused is blue.** In both Life games the status line or the count takes the cursor's colour while the game is paused, and is white while it runs. This is the "paused" sign suggested with the list.

What still differs, because the pictures are built differently: the walls are a box on 96 by 80 and a line above and below on 40 by 38, the 96 by 80 game names its pattern and the other shows only the count, and the 96 by 80 game starts running where the 40 by 38 game starts paused.

## 41. The 96 by 80 engine works only where a row is busy

**Status:** Accepted in outline by decision 38: "Sounds like a good idea." Built 2026-11-29.

The engine summed and totalled all twelve bytes of every row that had anything in it or beside it. Now it finds the first and last byte of a row with a cell in them, and works only from one to the other, a byte wider each way. Each buffer of sums keeps a note of the span outside which it is all zeros, and a buffer is cleared only where its last use reached further than its new one.

- **Spans, not a bit for each byte.** A model of both, in the session and not kept, gave spans about 1.5 times the speed on sparse patterns and a bit for each byte about 1.3. A span costs nothing per byte: the loops already ran from one byte to another.
- **What it gained, measured by `tools/check_life.py`:** the glider gun went from 5.0 generations a second to 6.2, an R-pentomino from 6.4 to 8.5, a field 8% full from 1.3 to 1.6. A field half full is unchanged at 1.0.
- **What it cost:** a lone glider went from 14.5 to 12.2. The worst case of a unit of work grew, because a buffer may have to be cleared, so a unit needs more of the timer before it may start and a little more of each frame is left idle. The model did not count that, which is why the gain is less than it said.
- **The last 1.5K of the ROM is nearly full:** 30 bytes free. The generation limit of decision 32 moved out of it to make room. It is now asked for one generation ahead, by the code in slice 0 that starts the engine.

## 42. A settings screen with sliders, for a paddle or a joystick

**Status:** Accepted in outline by decision 38, and built 2026-11-29 as proposed here. Michael: "Would love some settings to be sliders that the paddle controls, a button to jump between options, sliders to set." It has been checked with a model of a paddle. Nobody has turned a real one yet.

- **A line on the title's menu, SETUP, opens it.** It takes the place of the `G ---` line of decision 32, whose setting becomes the first slider.
- **Each setting is a row: a name, a value, and a bar** whose length is the value.
- **With a paddle:** the dial sets the lit row's value and the button goes on to the next row. The last row is DONE, and the button on it goes back to the title.
- **With a joystick:** up and down choose a row, left and right change its value, fire on DONE goes back.
- **The console tells which is plugged in** by whether the paddle's line ever charges. A paddle's button and a joystick's left and right arrive on the same pins, so it has to know.
- **The first sliders:** the number of generations, and Red v Blue's cells to place and drops to start with. Those two numbers were guesses in decision 21, and a slider lets players settle them. The bigger Red v Blue board becomes a slider when it exists.
- **Settings are kept from game to game**, as the one of decision 32 is, in bytes a move between programs does not clear.
- **It is a fourth program in the cartridge**, in the spare room of slice 4, with a third copy of the strip.

What a paddle can do elsewhere, as far as the timing has been worked out on paper:

- **On 96 by 80**, each row's first scanline has about 13 cycles to spare, enough to ask one paddle once a row. That gives 80 positions, one for each row. The second scanline has no room for another, so a second paddle cannot give 96 columns the same way. A paddle cursor there needs more thought.
- **On 40 by 38** a scanline has 7 cycles to spare and asking a paddle takes 8.
- **The four-player game** will have a kernel of its own, built round asking four paddles.

The headless console in `shared/tools/vcs.py` did not model paddles. It does now.

As built:

- **Three sliders:** GEN, with no limit, 100, 200, 300, 500 and 800. CELL, with 5, 6, 8, 10, 12, 15 and 20. DROP, with 0 to 9. The limits of decision 32 changed to fit three characters, so 1,000 became 800.
- **The dial's place is a count of scanlines.** Every scanline of the picture that is not part of a row's words asks whether the paddle's line has charged, and the screen counts those that say yes: 149 at most. A slider's value is that count divided by its step. No timer and no arithmetic is needed to read a paddle that way.
- **A paddle is known by a dial that has been turned.** A joystick's line never charges. The browser's emulator answers as a paddle that the mouse turns, which a first version took for a real one, so that the right arrow went on to the next row. Now a paddle is there only once its count has moved 3 scanlines from where it rested when the screen opened. And the browser player turns the emulator's paddles off.
- **The dial has dead places.** The paddle is not asked on the scanlines that draw a row's words, about fifteen at a time in four places. A turn that begins and ends inside one of them is not seen.
- **A row newly lit keeps its value until the dial has moved 3 scanlines.** Without that, stepping through the rows would force the dial's place on each one passed.
- **The console is not given a level yet**, and the bigger Red v Blue board is not a slider yet, because it does not exist.

## 43. The landing page sells it the way a 1981 box did

**Status:** Accepted, 2026-11-29. Michael: "Should we revamp the landing page to fit the old Atari 2600 marketing style, over-the-top marketing and images that don't resemble the game, with some real screens in the marketing."

- **A box front**, laid out as his other Atari boxes are: a brand band, the title, three rules in the game's colours, a painting in a window, a foot band.
- **Paintings that are nothing like the game**, made as `art/README.md` says, with the same tool and model as his other boxes.
- **Copy in the voice of the period**, loud and in the second person. It may exaggerate a feeling. It may not state a fact that is false: a first draft said the game never happens the same way twice, which Life, being a fixed rule, does not allow, and that line went.
- **Real screens beside the paintings**, under the old heading "Actual game screens", with a line that says the paintings are how it feels and the screens are how it looks.
- **The measured claims stay as they were**, lower on the page.

## 44. The page's address is b3s23.retroverse.studio

**Status:** Accepted, 2026-11-29. Michael added the name at his DNS provider and asked whether it was the better address. It is: it matches Stella's Evolution and his other pages, and does not change if the repository moves. A `CNAME` file at the top of the repository tells GitHub Pages to answer to it.

## 45. Four colours on joysticks, with the console filling the empty seats

**Status:** Accepted, 2026-11-29. Michael asked: "Is there a version with say joystick and 3 computer, or let the user toggle around and complete 1, 2, 3, 4 and any they leave out is filled with a computer generated seed?" I proposed the second, with corners in place of a toggle, and he said "go". It is built, as QUAD on the menu, and nobody has played it.

Decision 24 put four colours on paddles, for four people. This comes first because it needs no hardware Michael has to dig out, and one person can play it.

- **The seats work as decision 39's do.** Nobody chooses a number of players. Whoever is setting up places cells for any colours they like. At RESET, a colour with no cells is the console's and gets ten in its corner.
- **A cursor has no colour of its own while setting up.** It takes the colour of the corner it is in: red top left, blue top right, green bottom left, yellow bottom right. So one joystick can seed all four colours, which is the "toggle around" Michael asked for, with no button spent on it.
- **In the run a person plays red or blue only.** There are two joysticks, and the left one is red and the right one blue. Green and yellow are the console's from RESET on, even where a person placed their cells. Four people need four controllers, and that is still decision 24's paddles.
- **The rule is Immigration done twice.** A colour is two bits, and a newborn takes each bit from the majority of its three parents. With two or three parents alike that gives their colour. With three different, the two colours that share no bit cancel and the third wins. QuadLife, as I remember it, gives the fourth colour there. Ours gives a parent's, which costs nothing and reads well on the board: the colours that cancel are the ones in opposite corners.
- **Why that rule: the engine was already written.** Each bit's board is a game of Red v Blue. So the four-colour engine is Red v Blue's row routine, unchanged, run over a board in RAM page 2 and again over a board in page 3, the page that was unused. The only new arithmetic is the count of each colour.
- **Each line of the picture shows one colour.** A colour's cells are in one plane of each board, and only one RAM page can be read at a time, so a byte of picture is two reads and a change of page. A scanline has time for one colour. Each cell is two single lines of its colour in a row of eight. It has the look of Red v Blue's stripes, which Michael likes, and is thinner.
- **It has no slice of its own.** The seven slices were taken. Its parts are in what five of them had spare: controls in slice 0, frame and kernel in 1, counts in 3, the end of a generation in 5, engine steps and the console's player in 6. That leaves 14 bytes in slice 1 and 3 in slice 6.
- **The console's colours drop cells and show no cursor.** There are two missiles, and they are the players' cursors. A console colour looks at one random cell on its turn, one frame in four, and drops there if the cell is empty with two or three neighbours.

What is not as I told Michael before building it:

- **Speed.** I said 3.5 to 4 generations a second. It is 2.7. Two passes of an engine that runs at 5.5 give 2.75 before the counting, and I had the passes down as cheaper than they are.
- **The picture through a generation.** Between the two passes the boards disagree, and the kernel shows only cells that both have. So newborn cells appear late, and the board thins and fills with each generation. No cell shows in a wrong colour. Whether this looks bad on a television is for Michael to say.

Open: whether single lines of colour can be told apart on a real set, how the game plays, and whether the bars should count cells during setup.

## 46. Other rules for the 40 by 38 game, on the settings screen

**Status:** Accepted, 2026-11-30. Michael asked: "Is there a way we can change the 'rule'. Currently this uses Conway Game of Life rules, but I think I saw somewhere else there is maze and cities? So have something on the menus screen to set rule type? or mathematically too hards?" I said it was not hard mathematically, that the cost was speed and room, and proposed it for the 40 by 38 game only. He said "go", and added: "If we need to make the cartridge bigger, good to do so." It is built and checked by machine, and nobody has played it.

- **RULE is a fourth slider on the settings screen.** Its row shows the rule's name and nothing else: LIFE, MAZE, CITIES, CORAL, NIGHT, SEEDS. Six characters is all the strip has, and RULE plus a name would not fit. It is kept with the other settings, in a fourth byte that a move between programs does not clear.
- **The 40 by 38 game only.** Every engine on the cartridge asks two questions of each cell, all eight cells of a byte at once: is the nine-cell total 3, and is it 4? That is Life and nothing else. The 96 by 80 engine is in the last 1.5K, which has 24 bytes free. Red v Blue and QUAD give a newborn the colour of most of its three parents, and a rule like Walled Cities can give birth with five. The 40 by 38 engine's slice had room.
- **Life keeps its own engine and its speed.** A second engine runs every other rule. It works out, for the eight cells of a byte, whether the count of inputs worth 2 is at least 1, 2, 3 and 4. A rule is then two to four terms, each one of those four and a mask made from the cell and the total's low bit, XORed together. Each rule's terms are a few lines of its own code, reached through a pointer. Life's path costs one more untaken branch: its longest unit went from 1,334 cycles to 1,339 of the 1,344 it may have.
- **The other rules run at half speed.** About 3 generations a second where Life runs at 6. A row by the second engine takes up to 1,810 cycles, so with a rule other than Life a unit is given 29 ticks of the timer where Life's has 21.
- **Five rules, not six.** I proposed seven names with HighLife among them. The slice came out about 100 bytes short. HighLife went, because on a 40 by 38 grid it looks almost exactly like Life, and the rest was found by moving code: the rules' terms into the gap before the table of bit counts, the engine after it. Slice 3 has 2 bytes left.
- **No rule that gives birth with no neighbours, or one.** The engine's grid has no "outside", and B0 or B1 would fill empty space at once. None of the five does.
- **The cells change colour with the rule.** The status strip has six characters and shows the generation count, and there was no room in its font for the rules' names. So each rule has a colour: green for Life as before, yellow, orange, pink, violet and cyan.
- **The settings screen grew a row.** Its font moved to a page of its own to make room for the letters the names need. Z, I, F, M, A, T and H are new. S is drawn with the 5 and O with the 0, as before.
- **The cartridge stays 16K.** E7 tops out at 16K, and nothing here needed more. A bigger cartridge would mean another bank-switching scheme and moving every program.
- **The title's logo always runs by Life,** whatever RULE says. It is the cartridge's name.

What is not as I told Michael before building it:

- **No rule name in the 40 by 38 game.** I said the status line would show the rule as B3/S12345. Nine characters do not fit in six, and the strip's font is in a full page. The colour does that job.
- **HighLife is not there,** for the reason above.

Open: whether the colours read well on a television, and whether the rules are fun to play with or only to watch.

## 47. The rule changes as the game runs, and the colour can count generations

**Status:** Accepted, 2026-11-30. Michael asked whether the rule could change mid-game. I proposed the second joystick, and he asked for it as a setting that can be turned off, and for a colour setting: "either show the rule type or show the generations, say changes ever 100, 500 or 1000 generations". He added the flip: after the colours, "we fix the pieces black and make the background look coloured", to double the colours. He said "go". It is built and checked by machine, and nobody has played it.

- **SWAP, a fifth slider: ON or `--`.** With it ON, the second joystick's left and right step through the rules in the 40 by 38 game, running or paused. It starts ON, so the feature is found. The first joystick has no spare direction or button, and the second does nothing in that game otherwise.
- **A change waits for the generation under way.** The engine picks its rule as a generation starts and keeps it to the end, so every generation is one rule's. The colour changes at once. While a change is pending, an engine unit gets the longer of the two rules' time, so changing from a slow rule to Life mid-generation cannot overrun a frame. That took the last 2 bytes of slice 3.
- **HUE, a sixth slider: by the rule, 100, 500 or 1,000.** At a number, the cells step through eight colours, one step for each 100, 500 or 1,000 generations. None of the eight is blue, so the blue cursor shows on all of them. The step is worked out from the generation count, so it costs nothing in the engine, only a few dozen cycles once a frame.
- **Michael's flip, on 40 by 38.** Steps 8 to 15 make the cells black and the background the colour: sixteen steps in all. The background is written on the line above the grid, before the beam reaches the picture, and set back to black after it. One write each, in time the kernel had spare.
- **No flip on 96 by 80.** That game lights each cell every other frame. On black, a live cell is colour half the time, and reads. On a colour, it would be black half the time, half as dark as a live cell should be. So 96 by 80 takes the eight colours on black and starts again.
- **The settings screen has seven rows**, and needed more time before its picture to work them all out: its picture starts at line 26 where it started at 22. The last four blank lines at its foot paid for that.
- **The colour code is in slice 4**, called from the frame. Slice 4 has 12 bytes left, slice 2 27, slice 0 36.

Open: whether eight colours read well on a television, and whether the black-on-colour half looks good or only clever.

## Not yet decided

- How good the console should be at Red v Blue, and whether it should have levels.
- How big Red v Blue's board should be in the one binary.
- A second cartridge of early computing and AI ideas, on the same 16K hardware: Michael's idea of 2026-11-29. He named a Mandelbrot set, a Monte Carlo simulation, Bayesian statistics, ELIZA and flocking birds. Nothing is designed. It would be its own project, after this one.
- Whether cartridge 4's folder and ROM, still named `hires`, should be renamed now that they hold everything.

- A score for the solo game. The review's section 6 proposes one.
- NTSC only, or PAL as well.
- Sound: decision 27 has a note for each generation. A playhead, or anything richer, is open.
- Whether the solo game should give up some speed for more rows. The review's section 5 has the trade.

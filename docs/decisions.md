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

## Not yet decided

- A score for the solo game. The review's section 6 proposes one.
- NTSC only, or PAL as well.
- Sound: a fingerprint, a playhead, or both.
- Whether the solo game should give up some speed for more rows. The review's section 5 has the trade.

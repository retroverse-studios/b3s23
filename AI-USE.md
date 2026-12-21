# How AI was used to make B3/S23

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them.

## What generative AI models did

- Wrote the feasibility review, the decision log, the history and the list of sources in [`docs/`](docs/).
- Wrote the two engines in `docs/reference/engine-spike/` and the programs that measure them.
- Wrote the four cartridges in [`games/`](games/): the 6507 assembly, each `SPEC.md`, and the scripts that make their tables.
- Wrote the tests: the gates and the headless 2600 in [`shared/tools/`](shared/tools/), and each cartridge's own checks in its `tools/` folder.
- Wrote the manual ([`games/04-b3s23-hires/MANUAL.md`](games/04-b3s23-hires/MANUAL.md)), the README, the landing page (`index.html`) and the page round the browser player in `play/`.
- Made the three paintings in [`art/`](art/), one of them on the box front and one across the landing page. These came from a generative image model run on my own machine. The type on the box was set afterwards by a script. [`art/README.md`](art/README.md) has how.

The files in `shared/` come from my other Atari work, with small changes. That work was made the same way.

## What I did

The idea is mine: [`docs/00-original-concept.md`](docs/00-original-concept.md) has the messages the project started from, unchanged. I directed the work and decided what went into it. I check the work by playing it. I do not review the code line by line; the automated checks below do that job. I am a long-time watcher of the scene, not a 2600 expert.

## The song

*Two of Them Mine*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the manual's Red v Blue game, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailer

The trailer at the top of the game's page was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in it is recorded from the cartridge, played by a program. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## What AI did not make

- The Game of Life, which is John Conway's, from 1970. Immigration, the two-colour rule behind Red v Blue, is Don Woods's, from 1971.
- Life on the 2600 before this. CommaVid's Video Life drew 96 by 80 cells in 1981 or 1982, and the 96 by 80 game here is drawn the way it drew them. ZackAttack's 2015 demo is the highest-resolution Life on the console that we found.
- The 2013 program this project began with: a Life for the 2600 written by someone else, very probably RevEng of the AtariAge forum, which is not yet confirmed with him. It is not in this repository, and no code from it is in either engine here.
- The tools: the [dasm](https://dasm-assembler.github.io/) assembler, the Stella emulator, and Gopher2600, which renders the pictures the checks compare.
- Stellerator, the emulator in `play/`, from 6502.ts by Christian Speckner and contributors. It is release 1.1.2, unchanged, under its own MIT licence: [`play/LICENSE-stellerator.md`](play/LICENSE-stellerator.md).

[`docs/history.md`](docs/history.md) has the full credits. These people are the experts. I am not.

## How the work is checked

I have played B3/S23 in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, at each stage as it was built. I also have an UnoCart and a Wi-Fi cartridge, and will test on those next.

`make` in a cartridge's folder builds the ROM and runs every check that needs no person. Every cartridge passes its checks.

- Each cartridge's generations are compared with a reference written in Python, and its patterns and controls are checked.
- Five gates run on every build: the ROM's size, that every instruction is a documented opcode, that it writes only where it should, that every frame is 262 TV lines, and that every write to the picture lands in time. For the newest cartridge the frame gates run over 20 runs of 5,000 frames of random input.
- A sixth gate, `make pictures`, renders test cards and scenes in Gopher2600 and compares them with approved pictures.
- A script opens the browser player in headless Chrome and checks that the ROM runs.

The headless 2600 that the gates run in was itself written by generative AI models. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/b3s23/issues) or send a pull request.

## The project history

Every commit so far carries a co-author line that names the model which helped. Treat the whole of B3/S23 as made with AI help.

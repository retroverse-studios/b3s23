# Box art: B3/S23

- `box-front.png`: the composed box front, 1500 by 2000. The title, the bands and the rules are set by `shared/tools/compose_box.py` over painting A.
- `boxart-a.png`: the painting on the box. A scientist in a white coat sets a glowing green cube into a giant one, above a plain of green squares.
- `boxart-b.png`: the painting across the landing page. Two small figures on a chequered plain, under a green crystal hanging in a shaft of light.
- `boxart-c.png`: a third, not used. A figure before a glowing cube among green towers.

None of them looks like the game, and that is the idea. Boxes for the Atari 2600 were painted that way: the painting is how the game feels, and the screen is how it looks. The landing page shows real screens beside them and says which is which.

Rebuild the box front:

    python3 shared/tools/compose_box.py art/boxart-a.png art/box-front.png \
        --title "B3/S23" --tag "One rule. A whole universe." --focus 0.42

The landing page uses smaller copies, `docs/img/box-front.jpg` and `docs/img/key-art.jpg`. The second is a wide strip cut from painting B.

## How the paintings were made

With a generative image model run on the author's own machine: limn, with the SDXL model `juggernautXL_v9`, at 896 by 1152. The model cannot spell, so the prompt asks for no lettering and all the type is set afterwards. Three were made on 2026-11-29, seeds 11, 23 and 47. Seed 11 is painting A, seed 47 is B and seed 23 is C.

    limn -m juggernautXL_v9 -s 896x1152 --seed 11 \
      --negative "text, letters, numbers, words, typography, logo, watermark, signature, frame, border, photo, 3d render, anime" \
      -o boxart-a.png \
      "1981 vintage video game box art, epic airbrushed science fiction painting: a colossal checkerboard plain of glowing green cubes of light stretching to the horizon under a black starry sky, towers of luminous green cubes growing and crumbling, a squadron of small five-cube arrowhead ships flying diagonally overhead trailing light, in the foreground a heroic scientist in a white lab coat reaching out to place one glowing green cube, awe and wonder, immense scale, dramatic rim light, rich saturated gouache and airbrush, 1980s pulp science fiction illustration, no text"

The paintings are under CC BY-NC-SA 4.0 with the manual: `LICENSE-DOCS`.

# The code behind the glyphs

`GAME/src/NAME.py` draws one glyph, with masks, clips and strokes where they are the plain way to say it. `flatten.py` turns
that into paths only, one for each strength, as [the format](../ICON_GLYPHS.md#drawing-a-glyph) asks. `redraw.py` does both
and writes `packs/GAME/glyphs/NAME.svg`. Python alone, nothing to install (tried with 3.14 and 3.15).

```
python3 source/redraw.py                       every glyph
python3 source/redraw.py rac1/glove-of-doom    that one, and those whose code takes something from it
```

The first game shares six glyphs with the second (`bomb-glove`, `decoy-glove`, `swingshot`, `tesla-claw`, `visibomb-gun`,
`walloper`): their code is in `rac2/src/`, and both packs get the drawing.

Some scripts also draw `NAME-as-the-game.svg`: the glyph with the cuts and unevenness of the game's small picture, where the
one in the pack is made whole or regular. It stays beside the script's own drawing and goes into no pack.

## How one is made

The game's symbol is a picture of 32 by 32 points. Its opacity is read point by point, and circles, lines and curves are
fitted to its parts: that gives the numbers in the script, in the picture's own units. The head of each script says what the
symbol shows, what was measured, what is only a reading, and what is drawn otherwise on purpose. The drawing is then shrunk to
32 by 32 again and compared with the game's, and looked at beside it large and at 64, 40 and 24 points. Nothing is traced, and
the games' pictures are not here.

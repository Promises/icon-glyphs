# Icon glyphs

One-colour pictures of the Ratchet & Clank games' items, for [OpenRAC](https://github.com/OpenRAC/OpenRAC) mods: a common format, a
reader to copy into a mod, and glyphs to use.

A mod with a new weapon ships one drawing, and every mod that shows items can show it. A mod that shows
items needs no drawings of its own. A player can replace any of them.

**This is a draft.** No released mod reads the format yet, so it can still change. Ideas and objections are
welcome as issues.

| | |
|---|---|
| [`ICON_GLYPHS.md`](ICON_GLYPHS.md) | The format: where packs go, `icons.json`, how to draw a glyph, and which one counts |
| [`packs/rac1`](packs/rac1) | 38 glyphs for Ratchet & Clank: 33 items and five other things |
| [`packs/rac2`](packs/rac2) | 31 glyphs for Going Commando |
| [`packs/rac3`](packs/rac3) | 29 glyphs for Up Your Arsenal |
| [`source/`](source/) | The code that draws the three packs |
| [`items/`](items/) | The items of six games: number, name, category |
| [`reader/`](reader/) | A reader with a C interface, and its test |
| [`examples/`](examples/) | A mod with one new weapon, a mod that is only glyphs, and a HUD that only reads |

## The core mod

The repository is also an OpenRAC mod, `icon-glyphs`. It brings the glyphs above, reads everyone's packs, and answers
other mods through a [service](https://github.com/OpenRAC/OpenRAC/blob/develop/sdk/docs/mods-together.md): which glyph
counts, its picture, its colour, whose it is. A mod that asks it copies two small headers,
[`core/icon_glyphs_service.h`](core/icon_glyphs_service.h) and `reader/icon_glyphs_types.h`, and nothing else.

A mod can still read the packs by itself with the reader. A mod that only ships a pack needs neither. By itself the
core mod changes nothing in a game. Its own glyphs only fill gaps: every other pack goes over them.

## The glyphs

SVG, in `currentColor`, so whoever shows them gives the colour. Some have weaker parts, set by `opacity`.

They are new vector drawings that follow the games' own symbols closely, so that players know them at once.
All are fan-made. No file from the games is in this repository.

Each is drawn by a small Python script in [`source/`](source/), with every measure as a named number. To change one, change
its script and draw it again:

```
python3 source/redraw.py rac1/glove-of-doom
```

That also draws the glyphs that take something from it: the Drone Device wears the Glove of Doom's face. Without a name it
draws all of them.

## Licence

Copyright (c) 2026 Henning Berge. Everything here, the glyphs, the reader and the examples, is free software under the
GNU General Public License, version 2 or (at your option) any later version: `GPL-2.0-or-later`, see
[`LICENSE`](LICENSE). It comes without any warranty.

Ratchet & Clank belongs to Sony Interactive Entertainment. This project is not connected to Sony or Insomniac Games,
and the licence covers only the work done here.

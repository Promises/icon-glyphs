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
| [`items/`](items/) | The items of six games: number, name, category |
| [`reader/`](reader/) | A reader with a C interface, and its test |
| [`examples/`](examples/) | A mod with one new weapon, a mod that is only glyphs, and a HUD that only reads |

## The glyphs

SVG, in `currentColor`, so whoever shows them gives the colour. Some have weaker parts, set by `opacity`.

The first game's are original drawings. Those of the second and third are new vector drawings that follow the
games' own symbols closely, so that players know them at once. All are fan-made. No file from the games is in this repository.

## Licence

MIT for everything here, the glyphs of all three games included: see [`LICENSE`](LICENSE). The first game's were
drawn for the [Spiral Weapon Wheel](https://github.com/Promises/openrac-spiral-weapon-wheel), whose own copy is under
the GPL. Their author has put them under MIT here as well.

Ratchet & Clank belongs to Sony Interactive Entertainment. This project is not connected to Sony or Insomniac Games,
and the MIT licence covers only the work done here.

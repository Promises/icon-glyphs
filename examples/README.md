# Four examples

The test installs the first two and reads them. All four pass the manifest check of OpenRAC's packaging tool.

## 1. A mod with one new weapon (`1-new-weapon`)

A mod registers a weapon as item 36 of `rac1` and wants a picture of it wherever items are shown.

1. `openrac-mod.json` names its files' folder: `"assets": "assets"`.
2. `assets/icon-glyphs/icons.json` has one entry, for item `0x24`.
3. `only_if_name` keeps it to this weapon, should another mod use 36 too. It lists the gold version's
   name as well, because the name shown changes with it.
4. `levels` has the gold version's drawing, from level 2.
5. The colours for the wheel are in `readers`. A HUD never sees them.

The weapon's own code is not here: this part is the same whatever the weapon does.

## 2. A glyph for every item of one game (`2-whole-game`)

The pack [`packs/rac1`](../packs/rac1) as a mod: copy that folder to `assets/icon-glyphs`. It has 33 items (all but
the OmniWrench, which has no drawing yet) and five things. No line of code: `main.luau` is empty, because a mod needs a
script or a library.

For the wheel itself, the pack would also say `"base": true`. Then it fills gaps, and any other pack
goes over it.

## 3. A HUD that only reads (`3-hud-reader`)

Shows the quick select's eight items along the top of the picture, in its own colour, without a drawing
of its own.

1. On load it opens the reader with OpenRAC's plugins folder.
2. Each tick it reads the eight items, and for each whether its gold version is owned (level 2).
3. It asks for the glyph, makes a picture of it once, and writes in the log whose it is.
4. An item nobody has drawn is left empty.

It compiles against OpenRAC's current SDK. **It has not been run in the game.**

## 4. The same HUD, asking the core mod (`4-ask-the-core-mod`)

It does what example 3 does, with the service of the mod `icon-glyphs`: two headers to copy, no pack to read, no SVG
code. `"load": {"after": ["icon-glyphs"]}` says that it wants the core mod but can do without; then the strip is not
there. A mod that cannot do without has `"requires"` instead. It has been run in the game beside a second mod that
asks the same service.

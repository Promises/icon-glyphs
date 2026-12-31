# Icon glyphs, format 2 (draft)

A **glyph** is a picture of a game's item in one colour, a shape. Any OpenRAC mod can bring glyphs for
its items, and any mod can show them: a weapon wheel, a HUD, a menu, a map. Neither needs to know the
other.

- A mod with a new weapon ships one drawing. Every mod that shows items then has a picture of it.
- A mod that shows items ships no drawings. It asks which glyph counts for an item, and draws it.
- A player can replace any of them.

This follows on from the Spiral Weapon Wheel's icon packs (format 1). Those stay readable: see
[Format 1](#format-1).

| | |
|---|---|
| [`items/`](items/) | Every item of the six games: number, name, category, names at later levels |
| [`reader/`](reader/) | A reader to copy into a mod (C interface), its test, and a helper that turns a glyph into pixels |
| [`examples/`](examples/) | A mod with one new weapon; a glyph for every item of one game; a HUD that only reads |
| [`packs/`](packs/) | Glyphs for the first three games |

## Where packs go

A **pack** is a folder with an `icons.json` and its drawings.

| Folder | Whose |
|---|---|
| `<plugins>/<mod>/<assets>/icon-glyphs/` | A mod's. `<assets>` is the folder its `openrac-mod.json` names in `"assets"`. **Put yours here.** |
| `<plugins>/<mod>/icon-glyphs/` | A mod's, at its top. For a folder made by hand: OpenRAC's packaging tool leaves it out of the archive. |
| `<data>/icon-glyphs/<any name>/` | The player's packs, as many as they like |
| `<data>/icon-glyphs/` | The player's own changes, as a pack without a folder of its own |

`<plugins>` is OpenRAC's plugins folder, and `<data>` the game's data folder it is in. The player's
place is beside `texture_packs/` and belongs to no mod, so a mod's update never clears it.

A mod's packs count while the mod is switched on. This goes for every mod, also one made for another
game: the entries say which game they are for.

**A mod that is only glyphs** is a script mod with an empty script, because a mod needs a library or a
script to load (`examples/2-whole-game`).

## `icons.json`

```json
{
  "format": 2,
  "name": "Laser Pistol",
  "author": "A. Modder",
  "license": "CC BY 4.0",
  "glyphs": [
    {"game": "rac1", "item": "0x24", "glyph": "laser-pistol.svg", "name": "Laser Pistol", "category": "weapon"}
  ]
}
```

| The pack | |
|---|---|
| `format` | `2`. Required. |
| `glyphs` | The list. Required. |
| `name`, `author`, `license` | Whose it is and what others may do with it. Shown in logs. |
| `base` | `true`: the pack only fills gaps. It counts below every pack that is not a base. |

| A glyph | |
|---|---|
| `game` | The game's id. Required. |
| `item` | The item's number: `36`, or in hexadecimal as text **with its 0x**: `"0x24"`. |
| `thing` | Something that is not an item. See [Things](#things). An entry has an `item`, a `thing` or both. |
| `glyph` | The drawing: an `.svg` or `.png` inside the pack's folder, with `/` between folders. Required. |
| `name` | The item's name, in English. |
| `crop` | `false`: the drawing keeps its whole view box, for [layers](#layers). Without it `true`: the room around the shape is cut off. |
| `category` | See [Categories](#categories). |
| `behind` | Drawings that lie behind it, each in its own colour. See [Layers](#layers). |
| `levels` | Other drawings, names, hints, `crop` or `behind` at later levels. See [Levels](#levels). |
| `only_if_name` | A list of names. See [New weapons](#new-weapons-that-share-a-number). |
| `hints` | Values any reader may use. See [Hints](#hints). |
| `readers` | Values for one reader each, by its mod's id. |

### What a reader does with what it does not know

- **Fields** it does not know: ignored.
- **Another game's entries**, also a game nobody has heard of: ignored.
- **A category** it does not know: treated as if there were none.
- **An entry that is wrong** (a number that is none, a file that is not there): left out, with a line in
  the log. The rest of the pack counts.
- **A newer `format`**: the whole pack is left out, with a line in the log. The number only goes up when
  an older reader would get the pack wrong. New fields do not raise it.

### Categories

What kind of thing it is, so that a reader can group or colour items without a list of its own.

| | |
|---|---|
| `weapon` | What does damage, the wrench among them |
| `gadget` | What is used from the hand and is no weapon |
| `pack` | On the back: Heli-Pack, Levitator |
| `head` | Helmets and masks |
| `feet` | Boots |
| `hands` | Gloves worn as armour. A weapon that is a glove is a `weapon`. |
| `suit` | Armour and suits |
| `item` | All else: maps, keys, bolt grabbers, moves |

`items/` has each item's. A gold or upgraded weapon is still a `weapon`: that is its level.

### Things

What the games count or show but do not number as items. Names are lower case, with `-` between words.

| `thing` | Games |
|---|---|
| `bolt`, `nanotech`, `experience` | all |
| `ammo` | all. Alone: ammunition as such. With an `item`: that weapon's ammunition. |
| `raritanium` | rac1, rac2 |
| `platinum-bolt`, `titanium-bolt`, `skill-point` | where the game has them |
| `zoomerator`, `codebot`, `premium-nanotech`, `ultra-nanotech` | rac1 |
| `alpha-mod-speed`, `-ammo`, `-aiming`, `-impact`, `-area`, `-xp`, `-jackpot`, `-healing` | rac4 |
| `omega-mod-napalm`, `-time-bomb`, `-freeze`, `-mini-bomb`, `-morphing`, `-brainwash`, `-acid`, `-shock` | rac4 |

The list is open: use a new name when you need one, and a reader that does not ask for it never sees it.
A thing may have a `category` like an item. Its `name` is the game's own word for it where there is one, and a
plain description where there is none.
A reader that wants a weapon's ammunition asks for `ammo` with the item, and then for `ammo` alone.

### Levels

One item keeps one number while it is upgraded, so it has one entry. `glyph` and `name` are for level 1.
`levels` says what changes, and from where:

```json
{"game": "rac3", "item": 39, "glyph": "shock-blaster.svg", "name": "Shock Blaster", "category": "weapon",
 "levels": [{"from": 5, "glyph": "shock-cannon.svg", "name": "Shock Cannon"}]}
```

A reader takes the highest `from` that is not above the item's level. A level without a `glyph`,
a `name`, a `crop` or a `behind` keeps the one before it. Without `levels`, one drawing is for all, which is what the
games themselves mostly do.

**Level 1 is the item as first owned**, whatever the game's memory counts from:

| Game | Level | Where names change |
|---|---|---|
| `rac1` | 2 is the gold version | 2 |
| `rac2` | V1 to V4 | 2, and a word in front at 3 and 4 |
| `rac3` | V1 to V8 (the RY3NO V5) | 5, and a word in front from 6 |
| `rac4` | V1 to V99 | 10 and 11 |
| `rac5` | 1 to 8: 2 and 3 are V.2 and V.3, 4 the transformed weapon, 5 to 8 the Titan. The RYNO has 4, the last the RYNOCERATOR | every level |
| `rac6` | 1 to 8: 4 is the transformed weapon, 5 and up the Titan | on the disc, not checked |

**A drawing by level and a colour by level are two things.** In Going Commando the picture stays the same
and its colour tells the version. So the pack has one `glyph`, and the reader, who knows the level, picks
the colour. A pack that wants its own colours puts them in the levels, where `hints` and `readers` may
stand too. Each value there holds from that level on, and the others stay:

```json
{"game": "rac2", "item": 30, "glyph": "lancer.svg", "name": "Lancer", "category": "weapon",
 "readers": {"my-hud": {"colour": "#4060FF"}},
 "levels": [{"from": 2, "name": "Heavy Lancer", "readers": {"my-hud": {"colour": "#FFC040"}}}]}
```

### New weapons that share a number

A game has few free numbers (in `rac1` a mod's weapon is item 1 or 36), so two mods can pick the same
one. `only_if_name` ties a glyph to its own weapon: it counts only when the game shows the item under
one of these names, letter for letter. A reader that does not know the name takes the glyph anyway.

```json
{"game": "rac1", "item": "0x24", "only_if_name": ["Laser Pistol"], "glyph": "laser-pistol.svg"}
```

Write the names in UTF-8, as everything in `icons.json`. The games keep accented letters as bytes of their own
(`É` is 0x88 in `rac1` and `rac2`, 0x90 in `rac3`), and a reader turns those into letters before it compares.
The reader here knows them for these three games.

**In `rac1` this does not tell two mods' weapons apart yet.** OpenRAC does not give other mods the name of a weapon
registered with `rac1_weapon_register`, so a reader has to treat it as not known.

### Hints

`hints` are for every reader. Two are defined so far:

- `wrap`: where a long name may break, marked with `|`: `"Hydro-|displacer"`. Use it only when the shown
  name is this text without the `|`, or also without a hyphen just before it.
- `colour`: the colour this glyph is meant to have, `"#RRGGBB"`. Meant for [layers](#layers), whose colours belong
  together. A reader may use its own instead, and needs one anyway, for a glyph without the hint.

`readers` holds what only one reader understands, under its mod's id. The Spiral Weapon Wheel reads its
colours there. Others leave the block alone:

```json
"readers": {"spiral-weapon-wheel": {"wash": "#803030", "glyph_color": "#FFD0D0", "selected_glyph_color": "#FFFFFF"}}
```

A value is text, a number, `true` or `false`.

## A pack without `icons.json`

Files named by the item's number in hexadecimal, in a folder named for the game: `rac3/27.svg` is item
39. For a player with one drawing: `<data>/icon-glyphs/rac3/27.svg`. A pack with an `icons.json` is read
from that alone.

## Drawing a glyph

Two formats, both full ones: a reader takes both.

**SVG**, recommended: sharp at any size, and small.

- As many `<path>` elements as the drawing needs, each `fill="currentColor"`.
- A `viewBox` of any size. The reader crops the drawing to its shape, so room around it is not
  kept, unless the entry says [`"crop": false`](#layers).
- `fill-rule="evenodd"` or the default.
- `opacity` (or `fill-opacity`) on a path: its **strength**, from 0 to 1.
- Not used: masks, clip paths, filters, gradients, text, `<use>` and pictures inside. Flatten a drawing
  that has them. Put opacity on the paths and not on a group around them, because simple SVG readers get
  nested opacity wrong.

**PNG**: white on transparent, 128 pixels a side or more. Its alpha is the strength.

**One colour, in more than one strength.** A glyph can be a flat shape, or have parts that are weaker, for
depth:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 384">
  <path fill="currentColor" d="…"/>
  <path fill="currentColor" opacity="0.6" d="…"/>
  <path fill="currentColor" opacity="0.3" fill-rule="evenodd" d="…"/>
</svg>
```

Where two paths lie over each other, their strengths add up as in any SVG. A reader gives the whole glyph
one colour and **keeps the strengths**: it multiplies its own opacity with them, and never cuts them down
to on and off.

Draw no colour, shadow, outline or frame: those are the reader's. It should still be clear at 24 pixels.

**Only your own drawings, or ones whose licence lets you.** Nothing taken from the games: no icon off
the disc, and none put through a tracing program. A new drawing that follows a game's symbol, so that
players know it at once, is fine. Say the licence in `license`, so that others know what they may do.

### Layers

One glyph has one colour. A symbol in two, such as a face on a coloured ball, is a glyph with something behind it:

```json
{"game": "rac5", "thing": "order-attack", "glyph": "order-attack.svg", "hints": {"colour": "#402010"},
 "behind": [{"glyph": "order-attack-back.svg", "colour": "#E69628"}]}
```

`behind` is a list, the lowest drawing first. A `colour` is what the drawing is meant to have; without one the reader
picks it. All the drawings must have **the same `viewBox`** (PNGs: the same size):

```xml
<!-- order-attack-back.svg: the ball -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <path fill="currentColor" d="M128 8a120 120 0 1 0 0 240a120 120 0 1 0 0-240z"/>
</svg>
<!-- order-attack.svg: the face, in the ball's middle -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <path fill="currentColor" d="M76 84h32v44h-32zM148 84h32v44h-32zM76 160h104v24h-104z"/>
</svg>
```

- The reader draws them on the same square, the lowest first and the glyph last, each with its whole view box:
  `behind` means `"crop": false`.
- They come from one entry, so from one pack. A pack that replaces the glyph replaces what is behind it too.
- The glyph alone must still be understood: a reader that shows one colour, or is older than `behind`, draws only that.

**`"crop": false` alone** keeps the view box of a glyph with nothing behind it. A reader that knows two things belong
together (`order-attack` and `order-attack-back` as two entries) can lay them over each other with it.

- With `false`, the view box (a PNG: the whole picture) is fitted to the reader's square, its longer side
  to the square's side, in the middle. What lies outside the view box is not drawn.
- The reader draws both on the same square, the back one first. The glyphs do not say that they belong
  together: here the reader knows both names, and a glyph alone is still a whole glyph.
- Leave `crop` out for all else. A cropped glyph fills its place whatever room its drawing has around it,
  so glyphs from different packs come out equally large.
- A pack may replace one layer alone, so keep to the view box and place of the layers you replace.
- A pack may also have a whole glyph (`order-attack`) and no layers of it. A reader that knows layers of an item
  compares whose they are (`from`): when the whole glyph is from another pack than its layers, the whole glyph
  counts, in one colour.
- A reader from before this field crops these glyphs too.

## Which glyph counts

Every reader must come to the same answer. The packs are put in one row, and **the last one that has the
item counts**:

1. The packs of the mods that are on, in the order of the `mods` list in `<plugins>/plugins.json` (the
   order the launcher shows and OpenRAC loads them in). Within one mod: `spiral-wheel-icons/`, then
   `<assets>/icon-glyphs/`, then `icon-glyphs/`.
2. `<plugins>/spiral-weapon-wheel/icons/`, the player's place in format 1.
3. The player's packs, `<data>/icon-glyphs/<name>/`, in the order of their names' UTF-8 bytes. (`10-x`
   comes before `9-x`, and `B` before `a`.)
4. `<data>/icon-glyphs/` itself.

Then:

- Packs with `"base": true` go before all others, in the same order among themselves.
- Within one pack, the last entry that fits counts.
- An entry "fits" when its game, its item and its thing are the ones asked for, and `only_if_name` does
  not speak against it.
- The entry that counts decides everything: drawing, name, levels, hints. Nothing is mixed in from the
  packs below it.
- Without `plugins.json` no mod is on, and only the player's packs count.

**A drawing that cannot be read** counts as not there: the reader takes the next entry down the row.

**A mod's own drawings, for itself alone,** are no pack for others. The reader takes them (`icon_glyphs_fallback`) for
that mod's questions, over the base packs and under all others.

**A base pack fills gaps.** A mod that has a picture of its own for an item, such as the game's icon, may prefer it to
a glyph from a base pack. The reader says which are (`icon_glyph.base`).

**Whose glyph is it?** A reader should be able to say so in its log, in one line, with what it stands
over:

```
rac1 item 0x0A level 1: "My bombs" (player:my-bombs), over "Spiral Weapon Wheel glyphs" (mod:spiral-weapon-wheel)
```

`mod:<id>` is a mod's pack, `player:<folder>` the player's.

## The games

An item's **number** is the one the game itself uses.

| Game | Items | What to know |
|---|---|---|
| `rac1` Ratchet & Clank | 2 to 35 | 1 and 36 are free for mods. No numbers for ammunition or bolts, in any of the games. |
| `rac2` Going Commando | 2 to 55 | Armour worn is the level of item 6. |
| `rac3` Up Your Arsenal | 2 to 151 | The numbers between two weapons (40 to 46) and from 156 on are rows for later levels, not items. Multiplayer counts its weapons differently: a reader turns them into these. |
| `rac4` Deadlocked, Gladiator | 1 to 19 | Mods are [things](#things). |
| `rac5` Size Matters | 1 to 24 | Mods cannot run in it yet. |
| `rac6` Secret Agent Clank | 1 to 39 | OpenRAC does not build it yet. |

How far the tables can be trusted (the last column in `items/` says it for each item):

- `rac2` and `rac3` were read out of the running games: `rac2` on NTSC-U, `rac3` on PAL. The other disc
  was not compared; the numbers should be the same.
- `rac1` and `rac4` are from OpenRAC's sources. The names of `rac4`'s weapons at 10 and 11 are missing.
- `rac5` was read from the NTSC-U disc's own item table and English texts.
- `rac6` has the right numbers, but the names were matched by hand and are **not checked**. 15 of its items
  have no name yet (`?`).

## Format 1

The wheel's packs work as they are, for good. A reader of format 2 takes them so:

| Format 1 | is |
|---|---|
| `spiral-wheel-icons/` in a mod's folder | its first pack (see [Which glyph counts](#which-glyph-counts)) |
| `icons` | `glyphs` |
| `"item": "24"`, without 0x | hexadecimal: 0x24. In format 2 this is an error, because it was too easy to get wrong. |
| `special` | `thing` |
| `wash`, `glyph_color`, `selected_glyph_color` | the same in `readers` → `spiral-weapon-wheel` |
| `wrap` | the same in `hints` |
| `"category": "gold"` | `weapon`, with `"category": "gold"` for the wheel |

Two things change for the player:

- A pack in a mod that is **switched off** no longer counts. (A folder that is no mod at all still does,
  below all mods.)
- Mods' packs go by the launcher's order, no longer by their folders' names.

A mod that wants both an old wheel and new readers to find its glyph ships both folders.

## The reader

[`reader/icon_glyphs.h`](reader/icon_glyphs.h) and `icon_glyphs.cpp`: C++17 inside, plain C outside, the
standard library and nothing else. Copy both into your mod.

```c
icon_glyphs_where where = {sizeof where, "rac3", plugins_folder, NULL};
icon_glyphs* packs = icon_glyphs_open(&where, log_line, NULL);

icon_glyphs_ask ask = {sizeof ask, 39, NULL, 5, "Shock Cannon"}; /* item, thing, level, shown name; then: 0 and NULL */
icon_glyph glyph = {sizeof glyph};
if (icon_glyphs_find(packs, &ask, &glyph)) {
    /* glyph.file, .name, .category, .pack, .from, .author, .license, .crop */
}
icon_glyphs_who(packs, &ask, line, sizeof line); /* the line for the log */
icon_glyphs_behind(&glyph, 0, &layer);           /* what lies behind it, glyph.layers of them */
```

`icon_glyphs_picture.h` and `.cpp` are a separate part: a glyph's file as white pixels with the
strength as alpha, ready for OpenRAC's `overlay_image_create`. It needs nanosvg and stb_image. One picture of
256 points takes some 3 to 10 ms (measured on a Mac), so make them while a level loads or one a frame, not all
at once when a wheel opens.
`icon_glyphs_picture_crop(glyph.file, side, glyph.crop, rgba)` does as the entry says; `icon_glyphs_picture`
always crops.

The test (`icon_glyphs_test.cpp`) builds with a compiler alone:

```
g++ -std=c++17 reader/icon_glyphs.cpp reader/icon_glyphs_test.cpp -o icon_glyphs_test && ./icon_glyphs_test examples
```

## Files, or a service of OpenRAC's?

OpenRAC lets one mod offer functions to others
([mods-together.md](https://github.com/OpenRAC/OpenRAC/blob/develop/sdk/docs/mods-together.md)). A mod
`icon-glyphs` could read all packs and answer everyone.

| For the service | For files and a copied reader |
|---|---|
| The packs are read once, by one piece of code: two readers cannot disagree. | The player installs nothing extra, and nothing breaks when a mod is missing. |
| A mistake is mended in one place. | A mod with only a drawing takes part without any code. So does a script mod, which can neither offer nor call a service. |
| A mod could add glyphs while the game runs. | Works in every version of OpenRAC, and in tools outside the game (an editor, a pack checker). |

The files are needed either way, since a drawing has to lie somewhere. So: **the files are the standard,
the reader is a convenience, and a service can come later without changing a single pack**. If it does,
its best home is OpenRAC itself, where script mods could ask too.

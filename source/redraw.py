#!/usr/bin/env python3
"""Draw glyphs again from their code, into packs/.

    python3 source/redraw.py                       every glyph
    python3 source/redraw.py rac1/glove-of-doom    that one, and those whose code takes something from it

source/GAME/src/NAME.py draws a glyph with masks, clips and strokes (source/GAME/NAME.svg, not kept in git);
flatten.py makes plain paths of it, packs/GAME/glyphs/NAME.svg. A drawing that comes out as it was is not
written. Standard library only.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PACKS = HERE.parent / "packs"
UNDERLAP = "0.25"                       # how far a weaker part runs under a full one, so that no hairline shows
SHARED = {"rac2": "rac1"}               # the first game's glyphs without code of their own are the second's


def with_followers(code: Path) -> list[Path]:
    """The code and all that imports it, directly or through another."""
    found = [code]
    for one in found:
        takes = re.compile(rf"^(from|import) {one.stem}\b", re.M)
        found += [other for other in sorted(one.parent.glob("*.py")) if other not in found and takes.search(other.read_text())]
    return found


def drawings_of(code: Path) -> list[Path]:
    """Where the glyph of CODE stands in the packs."""
    game, name = code.parent.parent.name, code.stem.replace("_", "-") + ".svg"
    out = [PACKS / game / "glyphs" / name]
    if (other := SHARED.get(game)) and not (HERE / other / "src" / code.name).exists() and (PACKS / other / "glyphs" / name).exists():
        out.append(PACKS / other / "glyphs" / name)
    return out


def redraw(code: Path) -> list[Path]:
    """Draws the glyph of CODE; which files became different."""
    subprocess.run([sys.executable, code.name], cwd=code.parent, check=True, stdout=subprocess.DEVNULL)
    drawn = code.parent.parent / (code.stem.replace("_", "-") + ".svg")
    if not drawn.exists():              # a part that other glyphs share
        return []
    with tempfile.TemporaryDirectory() as folder:
        flat = Path(folder) / drawn.name
        subprocess.run([sys.executable, HERE / "flatten.py", drawn, flat, "--underlap", UNDERLAP], check=True, stdout=subprocess.DEVNULL)
        text = flat.read_text()
    changed = [file for file in drawings_of(code) if not file.exists() or file.read_text() != text]
    for file in changed:
        file.write_text(text)
    return changed


def main(words: list[str]) -> None:
    codes = [] if words else sorted(HERE.glob("*/src/*.py"))
    for word in words:
        game, _, name = word.partition("/")
        first = HERE / game / "src" / (name.replace("-", "_") + ".py")
        if not first.is_file():
            sys.exit(f"there is no {first.relative_to(HERE.parent)}")
        codes += [code for code in with_followers(first) if code not in codes]
    with ThreadPoolExecutor() as pool:
        changed = [file for files in pool.map(redraw, codes) for file in files]
    for file in changed:
        print("changed:", file.relative_to(HERE.parent))
    print(f"{len(codes)} scripts run, {len(changed)} drawings changed")


if __name__ == "__main__":
    main(sys.argv[1:])

// The core mod's service as mods call it: two that ask at once, each with its own drawings; drawings that cannot be
// read; layers; the packs read again when a level loads; the glyphs the mod brings. core_test <the package's assets>.
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

#include "pictures.hpp"
#include "service.hpp"

namespace fs = std::filesystem;

namespace {

int g_checks = 0, g_failures = 0;
#define CHECK(c)                                                                       \
    do {                                                                               \
        ++g_checks;                                                                    \
        if (!(c)) {                                                                    \
            ++g_failures;                                                              \
            std::fprintf(stderr, "%s:%d: CHECK failed: %s\n", __FILE__, __LINE__, #c); \
        }                                                                              \
    } while (0)

fs::path g_root;
std::vector<std::string> g_log;
int g_level = -1;

void write(const std::string& file, const std::string& text) {
    fs::create_directories((g_root / file).parent_path());
    std::ofstream(g_root / file, std::ios::binary) << text;
}
int logged(const std::string& part) {
    int n = 0;
    for (const std::string& line : g_log) {
        n += line.find(part) != std::string::npos;
    }
    return n;
}
std::string square(int size) {
    const std::string a = std::to_string((256 - size) / 2), s = std::to_string(size);
    return "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 256 256\"><path fill=\"currentColor\" d=\"M" + a + " " + a + "h" + s + "v" + s +
           "h-" + s + "z\"/></svg>";
}
std::string pack(const std::string& name, const std::string& glyphs) {
    return "{\"format\": 2, \"name\": \"" + name + "\", \"glyphs\": [" + glyphs + "]}";
}

struct Got {
    int ok = 0;
    icon_glyph glyph = {};
    icon_glyphs_pixels pixels = {};
};
Got picture(const icon_glyphs_service& s, const char* caller, int item, int layer = -1, int side = 256) {
    const icon_glyphs_ask ask = {sizeof ask, item, nullptr, 1, nullptr, 0, caller};
    Got g;
    g.glyph.size = sizeof g.glyph;
    g.pixels.size = sizeof g.pixels;
    g.ok = s.picture(&ask, side, layer, &g.glyph, &g.pixels);
    return g;
}
std::string from(const Got& g) { return g.ok != 0 ? g.glyph.from : ""; }

const icon_glyphs_service& begin(const char* game) {
    g_log.clear();
    core::Host host;
    host.game = game;
    host.plugins = (g_root / "plugins").string();
    host.data = (g_root / "data").string();
    host.level = [] { return g_level; };
    host.log = [](const std::string& line) { g_log.push_back(line); };
    return core::start(std::move(host));
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        return 2;
    }
    g_root = fs::temp_directory_path() / "icon-glyphs-core-test";
    fs::remove_all(g_root);
    // The core mod in the middle of the list: a mod before it, one after it, one that is broken.
    fs::create_directories(g_root / "plugins/icon-glyphs");
    fs::copy(argv[1], g_root / "plugins/icon-glyphs/assets", fs::copy_options::recursive);
    write("plugins/icon-glyphs/openrac-mod.json", R"({"assets": "assets"})");
    write("plugins/plugins.json", R"({"mods": [{"id": "before", "enabled": true}, {"id": "icon-glyphs", "enabled": true},
        {"id": "after", "enabled": true}, {"id": "broken", "enabled": true}]})");
    write("plugins/before/icon-glyphs/icons.json", pack("Before", R"({"game": "rac1", "item": 9, "glyph": "a.svg"}, {"game": "rac1", "item": 10, "glyph": "a.svg"},
        {"game": "rac1", "item": 11, "glyph": "a.svg", "behind": [{"glyph": "bad.svg"}]})"));
    write("plugins/before/icon-glyphs/a.svg", square(100));
    write("plugins/before/icon-glyphs/bad.svg", "<svg");
    write("plugins/after/icon-glyphs/icons.json", pack("After", R"({"game": "rac1", "item": 10, "glyph": "b.svg"},
        {"game": "rac1", "item": 9, "glyph": "bad.svg"}, {"game": "rac1", "item": 36, "glyph": "b.svg", "behind": [{"glyph": "back.svg", "colour": "#112233"}]})"));
    write("plugins/after/icon-glyphs/b.svg", square(60));
    write("plugins/after/icon-glyphs/back.svg", square(200));
    write("plugins/after/icon-glyphs/bad.svg", "<svg");
    write("plugins/broken/icon-glyphs/icons.json", "{");
    write("wheel/rac1/0c.svg", square(40));
    write("hud/rac1/0c.svg", square(80));

    const icon_glyphs_service& s = begin("rac1");
    CHECK(g_log.empty());  // nothing is read before the first question
    const std::uint32_t first = s.generation();
    CHECK(logged("the packs read in ") == 1 && logged("broken/icon-glyphs/icons.json: left out") == 1);
    CHECK(logged("a base pack") == 1);

    // The mods' packs over the core mod's own, before it in the list or after it.
    CHECK(from(picture(s, nullptr, 10)) == "mod:after" && picture(s, nullptr, 10).pixels.width == 62 && picture(s, nullptr, 10).glyph.base == 0);
    CHECK(from(picture(s, nullptr, 13)) == "mod:icon-glyphs" && picture(s, nullptr, 13).glyph.base == 1);
    // A drawing that cannot be read, or something behind it: the next one down. Said once.
    CHECK(from(picture(s, nullptr, 9)) == "mod:before" && from(picture(s, nullptr, 9)) == "mod:before" && logged("after/icon-glyphs/bad.svg cannot be used") == 1);
    CHECK(from(picture(s, nullptr, 11)) == "mod:icon-glyphs");
    // Layers: whole view boxes, on one square.
    const Got front = picture(s, nullptr, 36), back = picture(s, nullptr, 36, 0);
    CHECK(front.ok == 1 && front.glyph.layers == 1 && front.pixels.width == 256 && back.pixels.width == 256 && front.pixels.rgba != back.pixels.rgba);
    CHECK(back.pixels.rgba[(60 * 256 + 60) * 4 + 3] == 255 && front.pixels.rgba[(60 * 256 + 60) * 4 + 3] == 0 && picture(s, nullptr, 36, 1).ok == 0);
    // Two mods, each with drawings of its own, asking in turn.
    CHECK(s.add_fallback("wheel", (g_root / "wheel").string().c_str()) == 1 && s.add_fallback("hud", (g_root / "hud").string().c_str()) == 1);
    const std::uint32_t second = s.generation();
    CHECK(second != first);
    for (int i = 0; i < 3; ++i) {
        CHECK(from(picture(s, "wheel", 12)) == "own:wheel" && picture(s, "wheel", 12).pixels.width == 42);
        CHECK(from(picture(s, "hud", 12)) == "own:hud" && picture(s, "hud", 12).pixels.width == 82);
        CHECK(from(picture(s, nullptr, 12)) == "mod:icon-glyphs" && from(picture(s, "wheel", 10)) == "mod:after");
    }
    // The same picture is made once; another size is another.
    CHECK(picture(s, "wheel", 10).pixels.rgba == picture(s, "hud", 10).pixels.rgba && picture(s, "hud", 10, -1, 128).pixels.width == 32);
    // Another level: read again, and only what is new is said.
    CHECK(s.generation() == second);
    write("data/icon-glyphs/mine/rac1/0a.svg", square(20));
    CHECK(from(picture(s, "wheel", 10)) == "mod:after");
    g_level = 1;
    CHECK(from(picture(s, "wheel", 10)) == "player:mine" && s.generation() != second && from(picture(s, "wheel", 12)) == "own:wheel");
    const std::size_t lines = g_log.size();
    g_level = 2;
    CHECK(s.generation() != second && g_log.size() == lines);
    // Nonsense.
    CHECK(picture(s, nullptr, 10, -1, 0).ok == 0 && picture(s, nullptr, 10, -1, 5000).ok == 0 && picture(s, nullptr, 5000).ok == 0);
    const icon_glyphs_ask ask = {sizeof ask, 10, nullptr, 1, nullptr, 0, nullptr};
    CHECK(s.picture(&ask, 64, -1, nullptr, nullptr) == 0);

    // Every glyph the mod brings can be drawn.
    int drawn = 0;
    for (const char* game : {"rac1", "rac2", "rac3"}) {
        fs::remove(g_root / "plugins/plugins.json");
        write("plugins/plugins.json", R"({"mods": [{"id": "icon-glyphs", "enabled": true}]})");
        fs::remove_all(g_root / "data");
        const icon_glyphs_service& own = begin(game);
        for (int item = 0; item < 256; ++item) {
            drawn += picture(own, nullptr, item).ok;
        }
        CHECK(logged("cannot be used") == 0);
    }
    CHECK(drawn == 33 + 31 + 29);
    fs::remove_all(g_root);
    std::printf("core_test: %d checks, %d failed\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}

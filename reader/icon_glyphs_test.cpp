// The icon-glyphs reader's test: packs made in a folder of its own, and the three examples as they
// stand. Give the examples' folder: icon_glyphs_test <icon-glyphs/examples> [<assets/glyphs of the wheel>].
#include "icon_glyphs.h"
#if defined(ICON_GLYPHS_TEST_PICTURE)
#include "icon_glyphs_picture.h"
#endif

#include <cstddef>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>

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

// Paths as UTF-8 in std::string, in C++17 and after.
#if defined(__cpp_char8_t)
fs::path from_utf8(const std::string& s) { return fs::path(std::u8string(s.begin(), s.end())); }
#else
fs::path from_utf8(const std::string& s) { return fs::u8path(s); }
#endif
std::string utf8_of(const fs::path& p) {
    const auto s = p.u8string();
    return std::string(s.begin(), s.end());
}

fs::path g_root;
std::vector<std::string> g_log;

void write(const std::string& file, const std::string& text) {
    const fs::path p = g_root / from_utf8(file);
    fs::create_directories(p.parent_path());
    std::ofstream(p, std::ios::binary) << text;
}

bool logged(const std::string& part) {
    for (const std::string& line : g_log) {
        if (line.find(part) != std::string::npos) {
            return true;
        }
    }
    return false;
}

struct Packs {
    icon_glyphs* p;
    explicit Packs(const char* game = "rac3") {
        g_log.clear();
        const std::string plugins = utf8_of(g_root / "plugins");
        const icon_glyphs_where where = {sizeof where, game, plugins.c_str(), nullptr};
        p = icon_glyphs_open(&where, [](void*, const char* line) { g_log.push_back(line); }, nullptr);
    }
    ~Packs() { icon_glyphs_close(p); }
    Packs(const Packs&) = delete;
    Packs& operator=(const Packs&) = delete;

    icon_glyph find(int item, int level = 1, const char* name = nullptr, const char* thing = nullptr) const {
        const icon_glyphs_ask ask = {sizeof ask, item, thing, level, name, 0, nullptr};
        icon_glyph g = {};
        g.size = sizeof g;
        if (icon_glyphs_find(p, &ask, &g) == 0) {
            g.file = g.from = g.name = "";
        }
        return g;
    }
    std::string from(int item, const char* name = nullptr) const { return find(item, 1, name).from; }
    std::string who(int item, int level = 1) const {
        const icon_glyphs_ask ask = {sizeof ask, item, nullptr, level, nullptr, 0, nullptr};
        char text[512];
        icon_glyphs_who(p, &ask, text, sizeof text);
        return text;
    }
};

bool ends(const std::string& s, const std::string& end) { return s.size() >= end.size() && s.compare(s.size() - end.size(), end.size(), end) == 0; }

void fresh() {
    fs::remove_all(g_root);
    fs::create_directories(g_root / "plugins");
}

std::string pack(const std::string& entries, const std::string& more = "") { return "{\"format\": 2, " + more + "\"glyphs\": [" + entries + "]}"; }
const char kOne[] = R"({"game": "rac3", "item": 39, "glyph": "a.svg"})";

void add(const std::string& folder, const std::string& json) {
    write(folder + "/icons.json", json);
    for (const char* f : {"a.svg", "b.svg", "c.PNG"}) {
        write(folder + "/" + f, "x");
    }
}

void test_entries() {
    fresh();
    write("plugins/plugins.json", R"({"format": 1, "mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs", pack(R"(
        {"game": "rac3", "item": 39, "glyph": "a.svg", "name": "Shock Blaster", "category": "weapon", "new_field": [1, {"x": null}],
         "levels": [{"from": 6, "name": "Mega Shock Cannon"}, {"from": 5, "glyph": "b.svg", "name": "Shock Cannon"}],
         "hints": {"wrap": "Shock |Blaster", "size": 1.5, "flag": true, "deep": {}},
         "readers": {"wheel": {"wash": "#112233"}, "other": 3}},
        {"game": "rac3", "item": "0x2F", "glyph": "c.PNG", "category": "a-new-one"},
        {"game": "rac3", "thing": "bolt", "glyph": "a.svg"},
        {"game": "rac3", "item": 39, "thing": "ammo", "glyph": "b.svg"},
        {"game": "rac9", "item": "whatever"},
        {"game": "rac3", "item": "2F", "glyph": "a.svg"},
        {"game": "rac3", "item": -1, "glyph": "a.svg"},
        {"game": "rac3", "item": 1.5, "glyph": "a.svg"},
        {"game": "rac3", "glyph": "a.svg"},
        {"game": "rac3", "item": 50, "glyph": "../a.svg"},
        {"game": "rac3", "item": 51, "glyph": "none.svg"},
        {"game": "rac3", "item": 52, "glyph": "a.gif"},
        {"game": "rac3", "item": 53, "glyph": "b\\a.svg"},
        {"game": "rac3", "item": 54, "glyph": "a.svg", "levels": [{"from": 1, "glyph": "b.svg"}]},
        7)",
        R"("name": "Pack \u00e9", "author": "Me", "license": "CC0", "future": 1, )"));
    const Packs p;
    CHECK(icon_glyphs_read(p.p) == 4);
    icon_glyph g = p.find(39);
    CHECK(ends(g.file, "plugins/m/icon-glyphs/a.svg") && std::string(g.name) == "Shock Blaster" && std::string(g.category) == "weapon");
    CHECK(std::string(g.pack) == "Pack \xC3\xA9" && std::string(g.author) == "Me" && std::string(g.license) == "CC0");
    CHECK(std::string(g.from) == "mod:m" && g.format == 2 && g.level == 1);
    CHECK(std::string(icon_glyphs_hint(&g, nullptr, "wrap")) == "Shock |Blaster" && std::string(icon_glyphs_hint(&g, nullptr, "size")) == "1.5");
    CHECK(std::string(icon_glyphs_hint(&g, nullptr, "flag")) == "true" && icon_glyphs_hint(&g, nullptr, "deep") == nullptr);
    CHECK(std::string(icon_glyphs_hint(&g, "wheel", "wash")) == "#112233" && icon_glyphs_hint(&g, nullptr, "wash") == nullptr);
    // Levels: the highest that is reached; a level without a glyph (or name) keeps the one below's.
    CHECK(ends(p.find(39, 0).file, "a.svg") && ends(p.find(39, 4).file, "a.svg"));
    g = p.find(39, 5);
    CHECK(ends(g.file, "b.svg") && std::string(g.name) == "Shock Cannon" && g.level == 5);
    g = p.find(39, 8);
    CHECK(ends(g.file, "b.svg") && std::string(g.name) == "Mega Shock Cannon" && g.level == 5);
    // Hexadecimal, a category nobody knows, things.
    CHECK(ends(p.find(47).file, "c.PNG") && std::string(p.find(47).category) == "a-new-one");
    CHECK(ends(p.find(-1, 1, nullptr, "bolt").file, "a.svg") && ends(p.find(39, 1, nullptr, "ammo").file, "b.svg"));
    CHECK(p.from(-1).empty() && std::string(p.find(-1, 1, nullptr, "ammo").file).empty() && p.from(2).empty());
    // Left out, each with its reason; another game's entry without a word.
    for (int item = 50; item <= 54; ++item) {
        CHECK(p.from(item).empty());
    }
    for (int n = 6; n <= 14; ++n) {
        CHECK(logged("entry " + std::to_string(n) + ": left out"));
    }
    CHECK(!logged("entry 5:") && !logged("entry 15:"));
}

// The drawing stays while its colour changes with the level (Going Commando's versions).
void test_colour_by_level() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs", pack(R"({"game": "rac2", "item": 30, "glyph": "a.svg", "hints": {"wrap": "x"},
        "readers": {"hud": {"colour": "#4060FF", "frame": 1}},
        "levels": [{"from": 3, "readers": {"hud": {"colour": "#FF4040"}}}, {"from": 2, "readers": {"hud": {"colour": "#FFC040"}}}]})"));
    const Packs p("rac2");
    const char* const colours[] = {"#4060FF", "#4060FF", "#FFC040", "#FF4040", "#FF4040"};
    for (int level = 0; level <= 4; ++level) {
        const icon_glyph g = p.find(30, level);
        CHECK(ends(g.file, "a.svg") && g.level == 1 && std::string(icon_glyphs_hint(&g, "hud", "colour")) == colours[level]);
        CHECK(std::string(icon_glyphs_hint(&g, "hud", "frame")) == "1" && std::string(icon_glyphs_hint(&g, nullptr, "wrap")) == "x");
    }
}

void test_crop() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs", pack(R"(
        {"game": "rac5", "thing": "order-attack", "glyph": "a.svg", "crop": false},
        {"game": "rac5", "item": 1, "glyph": "a.svg"},
        {"game": "rac5", "item": 2, "glyph": "a.svg", "crop": true},
        {"game": "rac5", "item": 3, "glyph": "a.svg", "crop": false,
         "levels": [{"from": 6, "glyph": "a.svg"}, {"from": 2, "glyph": "b.svg"}, {"from": 4, "crop": true}]},
        {"game": "rac5", "item": 4, "glyph": "a.svg", "crop": "false"},
        {"game": "rac5", "item": 5, "glyph": "a.svg", "levels": [{"from": 2, "crop": 0}]})"));
    write("plugins/m/spiral-wheel-icons/icons.json", R"({"format": 1, "icons": [{"game": "rac5", "item": 6, "glyph": "a.svg", "crop": false}]})");
    write("plugins/m/spiral-wheel-icons/a.svg", "x");
    write("icon-glyphs/rac5/07.svg", "x");
    const Packs p("rac5");
    CHECK(p.find(-1, 1, nullptr, "order-attack").crop == 0);
    CHECK(p.find(1).crop == 1 && p.find(2).crop == 1);
    // A level that does not say keeps the one before, with a drawing of its own too.
    CHECK(p.find(3).crop == 0 && p.find(3, 2).crop == 0 && ends(p.find(3, 2).file, "b.svg"));
    CHECK(p.find(3, 4).crop == 1 && p.find(3, 9).crop == 1);
    CHECK(p.from(4).empty() && p.from(5).empty() && logged("its \"crop\" is not") && logged("a level's \"crop\" is not"));
    // Format 1 has no such field, and plain files have no fields.
    CHECK(p.from(6) == "mod:m" && p.find(6).crop == 1 && p.from(7) == "player:icon-glyphs" && p.find(7).crop == 1);
}

icon_glyph ask_for(const Packs& p, int item, int skip, const char* caller, const char* name = nullptr) {
    const icon_glyphs_ask ask = {sizeof ask, item, nullptr, 1, name, skip, caller};
    icon_glyph g = {};
    g.size = sizeof g;
    if (icon_glyphs_find(p.p, &ask, &g) == 0) {
        g.file = g.from = g.name = "";
    }
    return g;
}

// The one below, base packs, and a caller's own drawings, which only that caller sees.
void test_below_and_own() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "core", "enabled": true}, {"id": "m", "enabled": true}]})");
    add("plugins/core/icon-glyphs", pack(R"({"game": "rac3", "item": 39, "glyph": "a.svg"}, {"game": "rac3", "item": 2, "glyph": "a.svg"},
        {"game": "rac3", "item": 3, "glyph": "a.svg"})", R"("base": true, )"));
    add("plugins/m/icon-glyphs", pack(kOne));
    add("own", R"({"format": 1, "icons": [{"game": "rac3", "item": 39, "glyph": "a.svg"}, {"game": "rac3", "item": 2, "glyph": "b.svg"}]})");
    add("own2", pack(R"({"game": "rac3", "item": 2, "glyph": "a.svg"})", R"("base": true, )"));
    const Packs p;
    const std::string own = utf8_of(g_root / "own"), own2 = utf8_of(g_root / "own2");
    CHECK(icon_glyphs_fallback(p.p, "wheel", own.c_str()) == 2 && icon_glyphs_fallback(p.p, "hud", own2.c_str()) == 1);
    CHECK(icon_glyphs_fallback(p.p, "wheel", own.c_str()) == 2 && icon_glyphs_read(p.p) == 7);  // once, and kept
    CHECK(std::string(ask_for(p, 39, 0, "wheel").from) == "mod:m" && ask_for(p, 39, 0, "wheel").base == 0);
    CHECK(std::string(ask_for(p, 39, 1, "wheel").from) == "own:wheel" && std::string(ask_for(p, 39, 2, "wheel").from) == "mod:core");
    CHECK(ask_for(p, 39, 2, "wheel").base == 1 && std::string(ask_for(p, 39, 3, "wheel").from).empty());
    CHECK(std::string(ask_for(p, 39, 1, nullptr).from) == "mod:core" && std::string(ask_for(p, 39, 1, "hud").from) == "mod:core");
    CHECK(std::string(ask_for(p, 2, 0, "wheel").from) == "own:wheel" && std::string(ask_for(p, 2, 0, "hud").from) == "own:hud");
    CHECK(ask_for(p, 2, 0, "hud").base == 0 && std::string(ask_for(p, 3, 0, "hud").from) == "mod:core");
}

// A pack with a folder for each game.
void test_by_game() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs/rac3", pack(kOne, R"("name": "Three", )"));
    add("plugins/m/icon-glyphs/rac1", pack(R"({"game": "rac1", "item": 9, "glyph": "b.svg"})"));
    add("icon-glyphs/rac3", pack(R"({"game": "rac3", "item": 2, "glyph": "a.svg"})"));
    CHECK(std::string(Packs().find(39).pack) == "Three" && Packs("rac1").from(9) == "mod:m" && Packs("rac1").from(39).empty());
    CHECK(Packs().from(2) == "player:rac3" && icon_glyphs_read(Packs().p) == 2);  // the player's, once
}

// What lies behind a glyph, by level.
void test_behind() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs", pack(R"(
        {"game": "rac3", "item": 1, "glyph": "a.svg", "behind": [{"glyph": "b.svg", "colour": "#C04020"}, {"glyph": "c.PNG"}],
         "levels": [{"from": 2, "glyph": "b.svg"}, {"from": 3, "behind": [{"glyph": "a.svg"}]}, {"from": 4, "behind": []}]},
        {"game": "rac3", "item": 2, "glyph": "a.svg"},
        {"game": "rac3", "item": 3, "glyph": "a.svg", "behind": [{"glyph": "none.svg"}]},
        {"game": "rac3", "item": 4, "glyph": "a.svg", "behind": "b.svg"})"));
    const Packs p;
    icon_glyph_layer l = {};
    l.size = sizeof l;
    icon_glyph g = p.find(1);
    CHECK(g.layers == 2 && g.crop == 0 && icon_glyphs_behind(&g, 0, &l) == 1 && ends(l.file, "/b.svg") && std::string(l.colour) == "#C04020");
    CHECK(icon_glyphs_behind(&g, 1, &l) == 1 && ends(l.file, "/c.PNG") && std::string(l.colour).empty() && icon_glyphs_behind(&g, 2, &l) == 0);
    CHECK(p.find(1, 2).layers == 2 && ends(p.find(1, 2).file, "/b.svg"));
    g = p.find(1, 3);
    CHECK(g.layers == 1 && icon_glyphs_behind(&g, 0, &l) == 1 && ends(l.file, "/a.svg"));
    CHECK(p.find(1, 4).layers == 0 && p.find(1, 4).crop == 1 && p.find(2).layers == 0);
    g = p.find(2);
    CHECK(icon_glyphs_behind(&g, 0, &l) == 0 && icon_glyphs_behind(nullptr, 0, &l) == 0 && icon_glyphs_behind(&g, -1, &l) == 0);
    CHECK(p.from(3).empty() && p.from(4).empty() && logged("in its \"behind\": there is no file none.svg") && logged("its \"behind\" is not a list"));
}

// Names as the games keep them: an A with an accent, a b, and so on, in their own bytes.
void test_letters() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    std::string entries;
    for (const char* game : {"rac1", "rac2", "rac3", "rac4"}) {
        entries += std::string(entries.empty() ? "" : ",") + "{\"game\": \"" + game + "\", \"item\": 1, \"glyph\": \"a.svg\", \"only_if_name\": " +
                   "[\"\xC3\x81" "b\xC3\xBC\xC3\x9F \xC5\x93\xE2\x80\xA6\", \"Plain\"]}";
    }
    add("plugins/m/icon-glyphs", pack(entries));
    const char* const two = "\x80" "b" "\xA7\xAC \xB0\xAD";
    const char* const three = "\x8B" "b" "\xB5\x9E \xB7\xBD";
    CHECK(Packs("rac1").from(1, two) == "mod:m" && Packs("rac2").from(1, two) == "mod:m" && Packs("rac3").from(1, three) == "mod:m");
    CHECK(Packs("rac1").from(1, three).empty() && Packs("rac3").from(1, two).empty() && Packs("rac4").from(1, two).empty());
    CHECK(Packs("rac4").from(1, "Plain") == "mod:m" && Packs("rac3").from(1, "\xC3\x81" "b\xC3\xBC\xC3\x9F \xC5\x93\xE2\x80\xA6") == "mod:m");
    CHECK(Packs("rac3").from(1, "\xFF").empty());
}

// A caller built when icon_glyph ended at `entry`.
void test_smaller_glyph() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    add("plugins/m/icon-glyphs", pack(R"({"game": "rac3", "item": 39, "glyph": "a.svg", "crop": false, "hints": {"wrap": "x"}})"));
    const Packs p;
    const icon_glyphs_ask ask = {sizeof ask, 39, nullptr, 1, nullptr, 0, nullptr};
    icon_glyph g = {};
    g.size = static_cast<uint32_t>(offsetof(icon_glyph, crop));
    g.crop = 77;
    CHECK(icon_glyphs_find(p.p, &ask, &g) == 1 && g.crop == 77);
    const char* const wrap = icon_glyphs_hint(&g, nullptr, "wrap");
    CHECK(wrap != nullptr && std::string(wrap) == "x");
}

#if defined(ICON_GLYPHS_TEST_PICTURE)
// "crop": false keeps the view box: an SVG and a PNG of the same picture, two layers of one, and what
// lies outside of it.
void test_whole_picture(const fs::path& testdata) {
    static constexpr int side = 60;  // the view box is 60 x 40 on it, from row 10
    std::vector<unsigned char> rgba(side * side * 4);
    const auto alpha = [&rgba](int x, int y) { return static_cast<int>(rgba[static_cast<std::size_t>((y * side + x) * 4 + 3)]); };
    const auto near = [](int a, int b) { return a >= b - 2 && a <= b + 2; };
    const auto draw = [&rgba](const fs::path& file, int crop) { return icon_glyphs_picture_crop(utf8_of(file).c_str(), side, crop, rgba.data()) == 1; };
    // The box of all that is drawn, as "x0 y0 x1 y1".
    const auto box = [&alpha] {
        int x0 = side, y0 = side, x1 = -1, y1 = -1;
        for (int y = 0; y < side; ++y) {
            for (int x = 0; x < side; ++x) {
                if (alpha(x, y) > 40) {
                    x0 = x < x0 ? x : x0;
                    y0 = y < y0 ? y : y0;
                    x1 = x > x1 ? x : x1;
                    y1 = y > y1 ? y : y1;
                }
            }
        }
        return std::to_string(x0) + " " + std::to_string(y0) + " " + std::to_string(x1) + " " + std::to_string(y1);
    };
    for (const char* file : {"layer.svg", "layer.png"}) {
        CHECK(draw(testdata / file, 0) && box() == "40 20 49 29" && near(alpha(45, 25), 153));
        CHECK(draw(testdata / file, 1) && box() == "0 0 59 59" && near(alpha(30, 30), 153));
        const std::vector<unsigned char> cropped = rgba;
        CHECK(icon_glyphs_picture(utf8_of(testdata / file).c_str(), side, rgba.data()) == 1 && rgba == cropped);
    }
    // A face and the ball behind it: the face stays in the ball's middle.
    const std::string open = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 120 120\"><path fill=\"currentColor\" d=\"";
    write("ball.svg", open + "M10 10h100v100h-100z\"/></svg>");
    write("face.svg", open + "M40 50h40v20h-40z\"/></svg>");
    CHECK(draw(g_root / "ball.svg", 0) && box() == "5 5 54 54");
    CHECK(draw(g_root / "face.svg", 0) && box() == "20 25 39 34");
    // Beyond the view box nothing is drawn, on the side that has room for it either.
    write("beyond.svg", "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 60 40\"><path fill=\"currentColor\" d=\"M-9 30h99v99h-99z\"/></svg>");
    CHECK(draw(g_root / "beyond.svg", 0) && box() == "0 40 59 49");
    // Nothing in the view box: no glyph.
    write("nothing.svg", "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 60 40\"><path fill=\"currentColor\" d=\"M0 45h60v9h-60z\"/></svg>");
    CHECK(!draw(g_root / "nothing.svg", 0));
}

// One drawing in three strengths, as SVG (three paths, one with an even-odd hole, a view box of its
// own size and origin) and as PNG: the same pixels.
void test_strengths(const fs::path& testdata) {
    static constexpr int side = 90;  // the drawing is 90 x 60 on it, from row 15
    for (const char* file : {"three-strengths.svg", "three-strengths.png"}) {
        std::vector<unsigned char> rgba(side * side * 4);
        CHECK(icon_glyphs_picture(utf8_of(testdata / file).c_str(), side, rgba.data()) == 1);
        const auto alpha = [&rgba](int x, int y) { return static_cast<int>(rgba[static_cast<std::size_t>((y * side + x) * 4 + 3)]); };
        const auto near = [](int a, int b) { return a >= b - 2 && a <= b + 2; };
        CHECK(near(alpha(5, 45), 255) && near(alpha(45, 45), 153) && near(alpha(75, 45), 77));
        CHECK(alpha(15, 45) == 0 && near(alpha(15, 25), 255));  // the hole, and above it
        CHECK(alpha(45, 5) == 0 && alpha(45, 85) == 0);         // above and below the drawing
        CHECK(rgba[0] == 255 && rgba[1] == 255 && rgba[2] == 255);
    }
}
#endif

void test_order() {
    fresh();
    // The launcher's order, not the folders' names; one that is off does not count.
    write("plugins/plugins.json", R"({"format": 1, "mods": [{"id": "z", "enabled": true}, {"id": "off", "enabled": false},
        {"id": "a", "enabled": true, "settings": {}}, {"id": "wheel", "enabled": true}, {"id": "../x", "enabled": true}]})");
    write("plugins/z/openrac-mod.json", R"({"format": 2, "assets": "data/files"})");
    add("plugins/z/data/files/icon-glyphs", pack(kOne, R"("name": "Z assets", )"));
    add("plugins/off/icon-glyphs", pack(kOne));
    add("x/icon-glyphs", pack(kOne));
    CHECK(Packs().from(39) == "mod:z");
    add("plugins/z/icon-glyphs", pack(kOne, R"("name": "Z", )"));
    CHECK(std::string(Packs().find(39).pack) == "Z");
    add("plugins/a/icon-glyphs", pack(kOne, R"("name": "A", )"));
    CHECK(Packs().from(39) == "mod:a");
    // A base pack is below every other, wherever its mod is in the order.
    add("plugins/wheel/icon-glyphs", pack(std::string(kOne) + R"(, {"game": "rac3", "item": 2, "glyph": "b.svg"})", R"("base": true, "name": "Wheel", )"));
    CHECK(Packs().from(39) == "mod:a" && Packs().from(2) == "mod:wheel");
    CHECK(Packs().who(39) == "rac3 item 0x27 level 1: \"A\" (mod:a), over \"Z\" (mod:z), over \"Z assets\" (mod:z), over \"Wheel\" (mod:wheel)");
    CHECK(Packs().who(77).empty());
    // The player's: the old place, then the packs by name (bytes: capitals first), then the folder itself.
    write("plugins/spiral-weapon-wheel/icons/rac3/27.svg", "x");
    CHECK(Packs().from(39) == "player:spiral-weapon-wheel/icons");
    add("icon-glyphs/b", pack(kOne));
    add("icon-glyphs/C", pack(kOne));
    CHECK(Packs().from(39) == "player:b");
    write("icon-glyphs/rac3/0x27.png", "x");
    write("icon-glyphs/rac3/shock.png", "x");
    CHECK(Packs().from(39) == "player:icon-glyphs" && Packs().find(39).format == 0);
    { const Packs p; CHECK(logged("shock.png: left out")); }
    // In one pack the last entry counts.
    add("icon-glyphs", pack(std::string(kOne) + R"(, {"game": "rac3", "item": "0x27", "glyph": "b.svg"})"));
    CHECK(ends(Packs().find(39).file, "icon-glyphs/b.svg"));
    // No list: no mod is on. The player's still count.
    fs::remove(g_root / "plugins/plugins.json");
    CHECK(Packs().from(2).empty() && Packs().from(39) == "player:icon-glyphs");
}

void test_names() {
    fresh();
    // Two mods, one item: each glyph stays with its own weapon.
    write("plugins/plugins.json", R"({"mods": [{"id": "one", "enabled": true}, {"id": "two", "enabled": true}, {"id": "all", "enabled": true}]})");
    add("plugins/one/icon-glyphs", pack(R"({"game": "rac1", "item": 36, "glyph": "a.svg", "only_if_name": ["Laser", "Gold Laser"]})"));
    add("plugins/two/icon-glyphs", pack(R"({"game": "rac1", "item": 36, "glyph": "a.svg", "only_if_name": ["Hammer"]})"));
    const Packs p("rac1");
    CHECK(p.from(36, "Laser") == "mod:one" && p.from(36, "Gold Laser") == "mod:one" && p.from(36, "Hammer") == "mod:two");
    CHECK(p.from(36, "Bomb Glove").empty() && p.from(36) == "mod:two");
}

void test_format_1() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}, {"id": "off", "enabled": false}]})");
    const std::string one = R"({"format": 1, "name": "Old", "icons": [
        {"game": "rac1", "item": "10", "glyph": "a.svg", "category": "gold", "wash": "#010203", "wrap": "A|B"},
        {"game": "rac1", "special": "codebot", "glyph": "b.svg"}]})";
    add("plugins/m/spiral-wheel-icons", one);
    add("plugins/off/spiral-wheel-icons", one);
    {
        const Packs p("rac1");
        const icon_glyph g = p.find(0x10);  // format 1: a text is hexadecimal without its 0x too
        CHECK(std::string(g.from) == "mod:m" && g.format == 1 && std::string(g.category) == "weapon" && p.from(10).empty());
        CHECK(std::string(icon_glyphs_hint(&g, "spiral-weapon-wheel", "wash")) == "#010203" && std::string(icon_glyphs_hint(&g, nullptr, "wrap")) == "A|B");
        CHECK(std::string(icon_glyphs_hint(&g, "spiral-weapon-wheel", "category")) == "gold");
        CHECK(ends(p.find(-1, 1, nullptr, "codebot").file, "b.svg"));
    }
    // A folder that is no mod counted in format 1: still does, below the mods'.
    add("plugins/just-icons/spiral-wheel-icons", one);
    CHECK(Packs("rac1").who(0x10) == "rac1 item 0x10 level 1: \"Old\" (mod:m), over \"Old\" (mod:just-icons)");
    // Format 2 in the old folder, and a format from the future.
    add("plugins/m/spiral-wheel-icons", pack(R"({"game": "rac1", "item": 9, "glyph": "a.svg"})"));
    CHECK(Packs("rac1").from(9) == "mod:m");
    add("plugins/m/icon-glyphs", R"({"format": 3, "glyphs": []})");
    { const Packs p("rac1"); CHECK(logged("its format is not one of 1 to 2")); }
}

void test_damage() {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "m", "enabled": true}]})");
    for (const char* bad : {"", "[]", "{", "{\"format\": 2}", "{\"format\": 2, \"glyphs\": [1,]}", "{\"format\": 2, \"glyphs\": []} x",
                            "{\"format\": \"2\", \"glyphs\": []}", "{\"format\": 2, \"glyphs\": [\"\\ud800\"]}", "{\"a\": tru}"}) {
        add("plugins/m/icon-glyphs", bad);
        const Packs p;
        CHECK(p.p != nullptr && logged("left out (") && icon_glyphs_read(p.p) == 0);
    }
    add("plugins/m/icon-glyphs", std::string(100000, '['));
    { const Packs p; CHECK(logged("too deep")); }
    // The calls with nothing, and a caller with smaller structures.
    CHECK(icon_glyphs_open(nullptr, nullptr, nullptr) == nullptr && icon_glyphs_read(nullptr) == 0);
    const icon_glyphs_where no_game = {sizeof no_game, "", "", ""}, out_of_it = {sizeof out_of_it, "../x", "", ""}, nowhere = {sizeof nowhere, "rac1", nullptr, nullptr};
    CHECK(icon_glyphs_open(&no_game, nullptr, nullptr) == nullptr && icon_glyphs_open(&out_of_it, nullptr, nullptr) == nullptr);
    icon_glyphs* const empty = icon_glyphs_open(&nowhere, nullptr, nullptr);
    CHECK(empty != nullptr && icon_glyphs_read(empty) == 0);
    icon_glyphs_close(empty);
    icon_glyphs_close(nullptr);
    add("plugins/m/icon-glyphs", pack(kOne));
    const Packs p;
    const icon_glyphs_ask ask = {8, 39, "never read", 9, "never read", 9, "never read"};
    icon_glyph g = {};
    g.size = 16;  // its size and its file
    CHECK(icon_glyphs_find(p.p, &ask, &g) == 1 && ends(g.file, "a.svg") && g.name == nullptr && icon_glyphs_hint(&g, nullptr, "x") == nullptr);
    CHECK(icon_glyphs_find(p.p, nullptr, &g) == 0 && icon_glyphs_find(p.p, &ask, nullptr) == 0);
    char small[8];
    const icon_glyphs_ask whole = {sizeof whole, 39, nullptr, 1, nullptr, 0, nullptr};
    CHECK(icon_glyphs_who(p.p, &whole, small, sizeof small) > 8 && std::string(small) == "rac3 it");
}

// The examples as they are, installed as mods.
void test_examples(const fs::path& examples, const fs::path& wheel) {
    fresh();
    write("plugins/plugins.json", R"({"mods": [{"id": "rac1-glyphs", "enabled": true}, {"id": "laser-pistol", "enabled": true}]})");
    fs::copy(examples / "1-new-weapon", g_root / "plugins/laser-pistol", fs::copy_options::recursive);
    fs::copy(examples / "2-whole-game", g_root / "plugins/rac1-glyphs", fs::copy_options::recursive);
    // The example takes its pack from packs/rac1, as its page says.
    fs::create_directories(g_root / "plugins/rac1-glyphs/assets");
    fs::copy(examples / "../packs/rac1", g_root / "plugins/rac1-glyphs/assets/icon-glyphs", fs::copy_options::recursive);
    const Packs p("rac1");
    CHECK(!logged("left out"));
    CHECK(p.from(36, "Laser Pistol") == "mod:laser-pistol" && p.from(36, "Another mod's gun").empty());
    CHECK(ends(p.find(36, 2, "Gold Laser Pistol").file, "laser-pistol-gold.svg"));
    int n = 0;
    for (int item = 2; item <= 35; ++item) {
        const icon_glyph g = p.find(item);
        n += g.file[0] != '\0';
        CHECK(item == 8 || (g.name[0] != '\0' && g.category[0] != '\0'));
#if defined(ICON_GLYPHS_TEST_PICTURE)
        if (g.file[0] != '\0') {
            std::vector<unsigned char> rgba(64 * 64 * 4);
            CHECK(icon_glyphs_picture(g.file, 64, rgba.data()) == 1);
            // Its longer side reaches both edges of the square.
            const auto inked = [&rgba](int k, bool row) {
                for (int i = 0; i < 64; ++i) {
                    if (rgba[static_cast<std::size_t>((row ? k * 64 + i : i * 64 + k) * 4 + 3)] > 0) {
                        return true;
                    }
                }
                return false;
            };
            CHECK((inked(0, true) && inked(63, true)) || (inked(0, false) && inked(63, false)));
        }
#endif
    }
    CHECK(n == 33);  // every item but the OmniWrench
#if defined(ICON_GLYPHS_TEST_PICTURE)
    unsigned char pixel[4];
    write("empty.svg", "<svg xmlns=\"http://www.w3.org/2000/svg\"/>");
    write("not.png", "\x89PNG and no more");
    CHECK(icon_glyphs_picture(utf8_of(g_root / "empty.svg").c_str(), 1, pixel) == 0);
    CHECK(icon_glyphs_picture(utf8_of(g_root / "not.png").c_str(), 1, pixel) == 0 && icon_glyphs_picture("/none.svg", 1, pixel) == 0);
#endif
    // The wheel's own pack of format 1, unchanged, where a player would put it.
    if (!wheel.empty()) {
        fs::create_directories(g_root / "icon-glyphs");
        fs::copy(wheel / "rac1", g_root / "icon-glyphs/wheel", fs::copy_options::recursive);
        const Packs q("rac1");
        CHECK(!logged("left out") && q.from(10) == "player:wheel" && std::string(icon_glyphs_hint(&static_cast<const icon_glyph&>(q.find(3)), nullptr, "wrap")) == "Thruster-|Pack");
    }
}

}  // namespace

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr, "icon_glyphs_test <examples> [<the wheel's assets/glyphs>]\n");
        return 2;
    }
    g_root = fs::temp_directory_path() / from_utf8("icon-glyphs-test-\xC3\xA9");
    test_entries();
    test_colour_by_level();
    test_crop();
    test_smaller_glyph();
    test_below_and_own();
    test_by_game();
    test_behind();
    test_letters();
#if defined(ICON_GLYPHS_TEST_PICTURE)
    test_whole_picture(fs::path(argv[1]).parent_path() / "reader/testdata");
    test_strengths(fs::path(argv[1]).parent_path() / "reader/testdata");
#endif
    test_order();
    test_names();
    test_format_1();
    test_damage();
    test_examples(argv[1], argc > 2 ? argv[2] : "");
    fs::remove_all(g_root);
    std::printf("icon_glyphs_test: %d checks, %d failed\n", g_checks, g_failures);
    return g_failures == 0 ? 0 : 1;
}

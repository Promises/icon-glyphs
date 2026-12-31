// A mod that only reads glyphs: the quick select's eight items along the top of the picture. It
// ships no drawing: what it shows is what the installed packs have.
#include "openrac/mod.hpp"

#include "icon_glyphs.h"
#include "icon_glyphs_picture.h"

#include <array>
#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <vector>

namespace {

constexpr int kSide = 64;    // a glyph's pixels
constexpr int kSlots = 8;    // the quick select's
constexpr float kSize = 24;  // on the picture (512 x 448)

struct Strip {
    openrac::Mod* mod = nullptr;
    std::unique_ptr<icon_glyphs, decltype(&icon_glyphs_close)> packs{nullptr, &icon_glyphs_close};
    std::uint32_t slots = 0, gold = 0;     // the game's: int[8], and a byte for each item
    std::map<std::string, int> pictures;   // by file, cropped or not; 0: it cannot be drawn
    std::array<int, kSlots> shown{};       // each slot's picture, 0 for none

    // The picture for an item at a level, made once for each file.
    int picture(int item, int level) {
        icon_glyphs_ask ask = {sizeof ask, item, nullptr, level, nullptr, 0, nullptr};
        icon_glyph glyph = {};
        glyph.size = sizeof glyph;
        if (icon_glyphs_find(packs.get(), &ask, &glyph) == 0) {
            return 0;  // nobody drew it: the slot stays empty
        }
        const std::string key = std::string(glyph.crop != 0 ? "cropped " : "whole ") + glyph.file;
        const auto known = pictures.find(key);
        if (known != pictures.end()) {
            return known->second;
        }
        char who[512];
        icon_glyphs_who(packs.get(), &ask, who, sizeof who);
        mod->info(who);  // rac1 item 0x0A level 1: "..." (mod:...), over "..." (mod:...)
        std::vector<std::uint8_t> rgba(kSide * kSide * 4);
        const int image = icon_glyphs_picture_crop(glyph.file, kSide, glyph.crop, rgba.data()) != 0 ? mod->overlay_image_create(kSide, kSide, rgba.data()) : 0;
        pictures.emplace(key, image);
        return image;
    }

    void tick() {
        const openrac::Memory memory = mod->memory();
        const std::uint32_t slots_now = mod->relocate(slots), gold_now = mod->relocate(gold);
        for (std::uint32_t i = 0; i < kSlots; ++i) {
            const auto item = memory.read<std::int32_t>(slots_now + 4 * i);
            // Items here are 1 to 36. Ratchet & Clank's level: 2 for the gold version.
            shown[i] = item < 1 || item > 36 ? 0 : picture(item, memory.read<std::uint8_t>(gold_now + static_cast<std::uint32_t>(item)) != 0 ? 2 : 1);
        }
    }

    // The colour is the strip's own business: a glyph is only a shape.
    void draw(const openrac_overlay* overlay) const {
        for (std::size_t i = 0; i < shown.size(); ++i) {
            if (shown[i] != 0) {
                openrac::overlay_image(overlay, shown[i], 256.0f + (static_cast<float>(i) - 3.5f) * (kSize + 6), 24, kSize, kSize, 0, 0xFFE9A0E0u);
            }
        }
    }
};

Strip strip;

void load(openrac::Mod& mod) {
    if (mod.game() != "rac1") {
        throw openrac::Error("this mod is for Ratchet & Clank");
    }
    if (!mod.has_overlay_images()) {
        throw openrac::Error("this mod needs OpenRAC's overlay pictures (1.41)");
    }
    strip.mod = &mod;
    const bool ntsc = mod.version() == "ntsc";
    strip.slots = ntsc ? 0x00141EA0u : 0x00141FA0u;
    strip.gold = ntsc ? 0x0013E520u : 0x0013E620u;

    // Mods' packs are in the plugins folder; the player's own beside it, in the game's data folder.
    const std::string plugins = mod.plugins_folder();
    const icon_glyphs_where where = {sizeof where, "rac1", plugins.c_str(), nullptr};
    strip.packs.reset(icon_glyphs_open(&where, [](void*, const char* line) { strip.mod->info(line); }, nullptr));

    mod.on_frame([] { strip.tick(); });
    mod.on_overlay([](void*, const openrac_overlay* overlay) { strip.draw(overlay); });
}

}  // namespace

OPENRAC_MOD_CPP("quick-select-strip", "1.0.0", load)

// Example 3 again, by the core mod's service: the quick select's eight items along the top of the picture. No pack is
// read here and no file opened. Without the core mod the strip is not there.
#include "openrac/mod.hpp"

#include "icon_glyphs_service.h"

#include <array>
#include <cstdint>
#include <map>
#include <utility>

namespace {

constexpr int kSlots = 8;
constexpr float kSize = 24;  // on the picture (512 x 448)
constexpr const char* kId = "quick-select-strip-2";

struct Drawn {
    int image = 0;
    float width = 0, height = 0;  // its longer side is 1
};

openrac::Mod* s_mod;
const icon_glyphs_service* s_glyphs;
std::uint32_t s_slots, s_gold, s_generation;
std::map<std::pair<int, int>, Drawn> s_pictures;  // by item and level
std::array<Drawn, kSlots> s_shown;

Drawn picture(int item, int level) {
    const auto known = s_pictures.find({item, level});
    if (known != s_pictures.end()) {
        return known->second;
    }
    icon_glyphs_ask ask = {};
    ask.size = sizeof ask;
    ask.item = item;
    ask.level = level;
    ask.caller = kId;
    icon_glyphs_pixels pixels = {};
    pixels.size = sizeof pixels;
    Drawn drawn;
    if (s_glyphs->picture(&ask, 128, -1, nullptr, &pixels) != 0) {
        const auto longer = static_cast<float>(pixels.width > pixels.height ? pixels.width : pixels.height);
        drawn = {s_mod->overlay_image_create(pixels.width, pixels.height, pixels.rgba), static_cast<float>(pixels.width) / longer,
                 static_cast<float>(pixels.height) / longer};
    }
    s_pictures[{item, level}] = drawn;
    return drawn;
}

void tick() {
    if (s_glyphs->generation() != s_generation) {  // the packs were read again: another level
        s_generation = s_glyphs->generation();
        for (const auto& [key, drawn] : s_pictures) {
            s_mod->overlay_image_destroy(drawn.image);
        }
        s_pictures.clear();
    }
    const openrac::Memory memory = s_mod->memory();
    const std::uint32_t slots = s_mod->relocate(s_slots), gold = s_mod->relocate(s_gold);
    for (std::uint32_t i = 0; i < kSlots; ++i) {
        const auto item = memory.read<std::int32_t>(slots + 4 * i);
        s_shown[i] = item < 1 || item > 36 ? Drawn{} : picture(item, memory.read<std::uint8_t>(gold + static_cast<std::uint32_t>(item)) != 0 ? 2 : 1);
    }
}

void draw(void*, const openrac_overlay* overlay) {
    for (std::size_t i = 0; i < s_shown.size(); ++i) {
        const Drawn& d = s_shown[i];
        if (d.image != 0) {
            openrac::overlay_image(overlay, d.image, 256.0f + (static_cast<float>(i) - 3.5f) * (kSize + 6), 24, kSize * d.width, kSize * d.height, 0,
                                   0xFFE9A0E0u);
        }
    }
}

void load(openrac::Mod& mod) {
    if (mod.game() != "rac1" || !mod.has_overlay_images() || !mod.has_services()) {
        throw openrac::Error("this mod is for Ratchet & Clank, on an OpenRAC with interface 1.42");
    }
    s_mod = &mod;
    const bool ntsc = mod.version() == "ntsc";
    s_slots = ntsc ? 0x00141EA0u : 0x00141FA0u;
    s_gold = ntsc ? 0x0013E520u : 0x0013E620u;
    mod.on_mods_loaded([&mod] { s_glyphs = mod.service<icon_glyphs_service>(ICON_GLYPHS_SERVICE, 1); });
    mod.on_frame([] {
        if (s_glyphs != nullptr) {
            tick();
        }
    });
    mod.on_overlay(draw);
}

}  // namespace

OPENRAC_MOD_CPP("quick-select-strip-2", "1.0.0", load)

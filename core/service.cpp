// The core mod's service (service.hpp).
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#include "service.hpp"

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <memory>
#include <vector>

#include "../reader/icon_glyphs.h"
#include "pictures.hpp"

namespace core {

namespace {

struct Close {
    void operator()(icon_glyphs* packs) const { icon_glyphs_close(packs); }
};

struct State {
    Host host;
    std::unique_ptr<icon_glyphs, Close> packs;
    Pictures pictures;
    std::vector<std::string> lines, said;  // the reader's log: now, and as last shown
    int level = 0;
    std::uint32_t generation = 1;
};
State g;

// The packs, read at the first question of all and at the first after another level has loaded.
icon_glyphs* packs() {
    const int level = g.host.level();
    if (g.packs && level == g.level) {
        return g.packs.get();
    }
    const auto begin = std::chrono::steady_clock::now();
    g.lines.clear();
    if (!g.packs) {
        icon_glyphs_where where = {};
        where.size = sizeof where;
        where.game = g.host.game.c_str();
        where.plugins = g.host.plugins.c_str();
        where.data = g.host.data.empty() ? nullptr : g.host.data.c_str();
        g.packs.reset(icon_glyphs_open(&where, [](void*, const char* line) { g.lines.emplace_back(line); }, nullptr));
    } else {
        icon_glyphs_read(g.packs.get());
        g.pictures.check();
        ++g.generation;
    }
    g.level = level;
    const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - begin).count();
    if (g.lines != g.said) {  // said again only when something is different
        g.said = g.lines;
        for (const std::string& line : g.lines) {
            g.host.log(line);
        }
        char text[64];
        std::snprintf(text, sizeof text, "icon-glyphs: the packs read in %.1f ms", ms);
        g.host.log(text);
    }
    return g.packs.get();
}

icon_glyphs_ask whole(const icon_glyphs_ask* ask) {
    icon_glyphs_ask out = {};
    out.item = -1;
    if (ask != nullptr) {
        std::memcpy(&out, ask, std::min<std::size_t>(ask->size, sizeof out));
    }
    out.size = sizeof out;
    return out;
}

uint32_t generation() {
    packs();
    return g.generation;
}

int find(const icon_glyphs_ask* ask, icon_glyph* out) { return icon_glyphs_find(packs(), ask, out); }

int picture(const icon_glyphs_ask* asked, int side, int layer, icon_glyph* glyph_out, icon_glyphs_pixels* out) {
    if (out == nullptr || side < 1 || side > 1024) {
        return 0;
    }
    try {
        icon_glyphs* const all = packs();
        icon_glyphs_ask ask = whole(asked);
        icon_glyph glyph = {};
        glyph.size = sizeof glyph;
        for (; icon_glyphs_find(all, &ask, &glyph) != 0; ++ask.skip) {
            // The glyph and all that lies behind it, or none of it.
            const Picture* wanted = nullptr;
            bool good = true;
            for (int i = -1; i < glyph.layers && good; ++i) {
                icon_glyph_layer behind = {};
                behind.size = sizeof behind;
                const std::string file = i < 0 ? glyph.file : icon_glyphs_behind(&glyph, i, &behind) != 0 ? behind.file : "";
                std::string why;
                bool fresh = false;
                const Picture* const p = g.pictures.get(file, side, glyph.crop != 0, why, fresh);
                good = p != nullptr;
                wanted = i == layer ? p : wanted;
                if (!good && fresh) {
                    g.host.log("icon-glyphs: " + file + " cannot be used (" + why + "): the next glyph for it, if there is one");
                }
            }
            if (!good) {
                continue;
            }
            if (wanted == nullptr) {
                return 0;  // no such layer
            }
            if (glyph_out != nullptr) {
                const std::uint32_t size = std::min<std::uint32_t>(glyph_out->size, sizeof glyph);
                glyph.size = glyph_out->size;
                std::memcpy(glyph_out, &glyph, size);
            }
            const icon_glyphs_pixels pixels = {out->size, wanted->width, wanted->height, wanted->rgba.data()};
            std::memcpy(out, &pixels, std::min<std::size_t>(out->size, sizeof pixels));
            return 1;
        }
    } catch (...) {
    }
    return 0;
}

int who(const icon_glyphs_ask* ask, char* out, uint32_t size) { return icon_glyphs_who(packs(), ask, out, size); }

int add_fallback(const char* caller, const char* folder) {
    icon_glyphs* const all = packs();
    g.lines.clear();
    const int n = icon_glyphs_fallback(all, caller, folder);
    if (!g.lines.empty()) {  // read again
        ++g.generation;
        for (const std::string& line : g.lines) {
            if (std::find(g.said.begin(), g.said.end(), line) == g.said.end()) {
                g.host.log(line);
            }
        }
        g.said = g.lines;
    }
    return n;
}

}  // namespace

const icon_glyphs_service& start(Host host) {
    g = State{};
    g.host = std::move(host);
    static const icon_glyphs_service table = {
        sizeof table, generation, find, picture, icon_glyphs_behind, icon_glyphs_hint, who, add_fallback,
    };
    return table;
}

}  // namespace core

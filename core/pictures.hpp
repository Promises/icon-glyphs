// The core mod's pictures: a drawing's file as pixels, read once (icon_glyphs_service.h).
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <cstdint>
#include <map>
#include <string>
#include <tuple>
#include <vector>

namespace core {

struct Picture {
    int width = 0, height = 0;
    std::vector<std::uint8_t> rgba;
};

// The drawing in `file` (UTF-8): white, its strength as the alpha. `crop`: an SVG drawn with its view box's longer
// side at `side` pixels, or a PNG as it is, cut to the shape with a pixel of room; else the whole view box in the
// middle of a `side` square. False (and `why`) for one that cannot be drawn.
bool load_picture(const std::string& file, int side, bool crop, Picture& out, std::string& why);

class Pictures {
public:
    // The picture, or nullptr (and `why`; `fresh`: found out just now).
    const Picture* get(const std::string& file, int side, bool crop, std::string& why, bool& fresh);
    // Lets go of the pictures whose files have changed. The others stay where they are.
    void check();

private:
    struct Kept {
        std::uintmax_t size = 0;
        long long time = 0;
        bool ok = false;
        std::string why;
        Picture picture;
    };
    std::map<std::tuple<std::string, int, bool>, Kept> m_kept;
};

}  // namespace core

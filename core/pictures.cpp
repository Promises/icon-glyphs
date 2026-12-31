// The core mod's pictures (pictures.hpp).
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#include "pictures.hpp"

#include <algorithm>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <system_error>

#include "../reader/icon_glyphs_picture.h"

// Their code is in reader/icon_glyphs_picture.cpp.
#if defined(__GNUC__) || defined(__clang__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-function"
#pragma GCC diagnostic ignored "-Wsign-compare"
#endif
#define STBI_ONLY_PNG
#define STBI_NO_STDIO
#include "stb_image.h"
#include "nanosvg.h"
#include "nanosvgrast.h"
#if defined(__GNUC__) || defined(__clang__)
#pragma GCC diagnostic pop
#endif

namespace core {

namespace {

namespace fs = std::filesystem;

constexpr int kLargestPng = 4096;

fs::path path(const std::string& utf8) {
#if defined(__cpp_char8_t)
    return fs::path(std::u8string(utf8.begin(), utf8.end()));
#else
    return fs::u8path(utf8);
#endif
}

void stamp(const std::string& file, std::uintmax_t& size, long long& time) {
    std::error_code e;
    size = fs::file_size(path(file), e);
    const auto t = fs::last_write_time(path(file), e);
    time = e ? 0 : static_cast<long long>(t.time_since_epoch().count());
}

// Cut to where the alpha is, a pixel of room around it; white.
bool cut(const unsigned char* rgba, int width, int height, Picture& out) {
    const auto alpha = [&](int x, int y) { return rgba[(static_cast<std::size_t>(y) * static_cast<std::size_t>(width) + static_cast<std::size_t>(x)) * 4 + 3]; };
    int left = width, top = height, right = -1, bottom = -1;
    for (int y = 0; y < height; ++y) {
        for (int x = 0; x < width; ++x) {
            if (alpha(x, y) > 0) {
                left = std::min(left, x);
                right = std::max(right, x);
                top = std::min(top, y);
                bottom = std::max(bottom, y);
            }
        }
    }
    if (right < left) {
        return false;
    }
    left = std::max(0, left - 1);
    top = std::max(0, top - 1);
    right = std::min(width - 1, right + 1);
    bottom = std::min(height - 1, bottom + 1);
    out.width = right - left + 1;
    out.height = bottom - top + 1;
    out.rgba.assign(static_cast<std::size_t>(out.width) * static_cast<std::size_t>(out.height) * 4, 255);
    std::size_t at = 3;
    for (int y = top; y <= bottom; ++y) {
        for (int x = left; x <= right; ++x, at += 4) {
            out.rgba[at] = alpha(x, y);
        }
    }
    return true;
}

bool cropped(std::vector<char> bytes, int side, Picture& out, std::string& why) {
    if (bytes.size() > 4 && std::memcmp(bytes.data(), "\x89PNG", 4) == 0) {
        int width = 0, height = 0, channels = 0;
        const auto* const data = reinterpret_cast<const unsigned char*>(bytes.data());
        const int size = static_cast<int>(bytes.size());
        if (stbi_info_from_memory(data, size, &width, &height, &channels) == 0 || width > kLargestPng || height > kLargestPng) {
            why = "not a PNG, or larger than 4096 pixels";
            return false;
        }
        const std::unique_ptr<unsigned char, decltype(&stbi_image_free)> rgba(stbi_load_from_memory(data, size, &width, &height, &channels, 4),
                                                                              &stbi_image_free);
        why = rgba ? "nothing drawn in it" : "a damaged PNG";
        return rgba && cut(rgba.get(), width, height, out);
    }
    bytes.push_back('\0');
    const std::unique_ptr<NSVGimage, decltype(&nsvgDelete)> image(nsvgParse(bytes.data(), "px", 96.0f), &nsvgDelete);
    const std::unique_ptr<NSVGrasterizer, decltype(&nsvgDeleteRasterizer)> raster(nsvgCreateRasterizer(), &nsvgDeleteRasterizer);
    if (!image || !raster || image->shapes == nullptr || image->width <= 0.0f || image->height <= 0.0f) {
        why = "not an SVG with a shape";
        return false;
    }
    std::vector<unsigned char> rgba(static_cast<std::size_t>(side) * static_cast<std::size_t>(side) * 4);
    nsvgRasterize(raster.get(), image.get(), 0.0f, 0.0f, static_cast<float>(side) / std::max(image->width, image->height), rgba.data(), side,
                  side, side * 4);
    why = "nothing drawn in it";
    return cut(rgba.data(), side, side, out);
}

}  // namespace

bool load_picture(const std::string& file, int side, bool crop, Picture& out, std::string& why) {
    if (!crop) {
        out.width = out.height = side;
        out.rgba.assign(static_cast<std::size_t>(side) * static_cast<std::size_t>(side) * 4, 0);
        why = "cannot be read, or nothing is drawn in its view box";
        return icon_glyphs_picture_crop(file.c_str(), side, 0, out.rgba.data()) != 0;
    }
    std::ifstream in(path(file), std::ios::binary);
    std::vector<char> bytes((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    if (bytes.empty()) {
        why = "cannot be read";
        return false;
    }
    return cropped(std::move(bytes), side, out, why);
}

const Picture* Pictures::get(const std::string& file, int side, bool crop, std::string& why, bool& fresh) {
    const std::tuple<std::string, int, bool> key{file, side, crop};
    auto it = m_kept.find(key);
    fresh = it == m_kept.end();
    if (fresh) {
        Kept kept;
        stamp(file, kept.size, kept.time);
        kept.ok = load_picture(file, side, crop, kept.picture, kept.why);
        it = m_kept.emplace(key, std::move(kept)).first;
    }
    why = it->second.why;
    return it->second.ok ? &it->second.picture : nullptr;
}

void Pictures::check() {
    for (auto it = m_kept.begin(); it != m_kept.end();) {
        std::uintmax_t size = 0;
        long long time = 0;
        stamp(std::get<0>(it->first), size, time);
        it = size == it->second.size && time == it->second.time ? std::next(it) : m_kept.erase(it);
    }
}

}  // namespace core

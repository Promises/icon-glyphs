// The core mod's service without OpenRAC (icon_glyphs_service.h): mod.cpp gives it the folders and the level.
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <functional>
#include <string>

#include "icon_glyphs_service.h"

namespace core {

struct Host {
    std::string game, plugins, data;      // icon_glyphs_where's
    std::function<int()> level;           // the level loaded now
    std::function<void(const std::string&)> log;
};

// Starts the service (no pack is read before the first question), and its table.
const icon_glyphs_service& start(Host host);

}  // namespace core

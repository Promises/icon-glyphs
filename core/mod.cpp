// The core mod "icon-glyphs": glyphs for the first three games, and the service other mods ask
// (icon_glyphs_service.h). It changes nothing in a game by itself.
// Copyright (c) 2026 Henning Berge. SPDX-License-Identifier: GPL-2.0-or-later
#include "openrac/mod.hpp"

#include "service.hpp"

namespace {

void load(openrac::Mod& mod) {
    if (!mod.has_services()) {
        throw openrac::Error("this mod needs an OpenRAC in which mods can offer services (interface 1.42)");
    }
    core::Host host;
    host.game = std::string(mod.game());
    host.plugins = mod.plugins_folder();
    if (mod.game_data_dir(host.game, host.data) <= 0) {
        host.data.clear();  // the folder the plugins folder is in
    }
    host.level = [&mod] { return mod.loaded_level(); };
    host.log = [&mod](const std::string& line) { mod.info(line); };
    mod.provide(ICON_GLYPHS_SERVICE, 1, core::start(std::move(host)));
}

}  // namespace

OPENRAC_MOD_CPP("icon-glyphs", "0.9.0", load)

# Icon glyphs' core mod (core/), an OpenRAC native mod: the reader (reader/), the packs (packs/) and the service.
#
#   python3 tools/fetch_sdk.py                     # the SDK sdk.lock pins, into .sdk/
#   cmake -S . -B build -G Ninja
#   cmake --build build && ctest --test-dir build
#   python3 .sdk/openrac-mod-sdk-*/tools/package_mod.py build/package/icon_glyphs
#
# The reader alone needs none of this: see ICON_GLYPHS.md.
cmake_minimum_required(VERSION 3.20)
project(icon_glyphs LANGUAGES C CXX)

if(NOT OpenRACMod_DIR)
  if(DEFINED OPENRAC_SDK)
    set(OpenRACMod_DIR "${OPENRAC_SDK}/cmake")
  elseif(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/sdk.lock")
    file(READ "${CMAKE_CURRENT_SOURCE_DIR}/sdk.lock" lock)
    string(JSON sdk_version GET "${lock}" version)
    set(OpenRACMod_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.sdk/openrac-mod-sdk-${sdk_version}/cmake")
  endif()
endif()
find_package(OpenRACMod 1.42 REQUIRED)

set(core core/service.cpp core/pictures.cpp reader/icon_glyphs.cpp reader/icon_glyphs_picture.cpp)
openrac_add_mod(icon_glyphs MANIFEST openrac-mod.json SOURCES core/mod.cpp ${core})
target_compile_features(icon_glyphs PRIVATE cxx_std_17)
target_include_directories(icon_glyphs PRIVATE core reader)
target_include_directories(icon_glyphs SYSTEM PRIVATE core/third_party)

# The packs go into the mod's assets, a folder a game. There they are base packs: the glyphs of every other mod, and
# the player's, go over them. (Copied by hand into the player's folder they are packs like any other.)
get_target_property(package icon_glyphs OPENRAC_MOD_PACKAGE_DIR)
foreach(game rac1 rac2 rac3)
  file(READ packs/${game}/icons.json pack)
  string(REPLACE "\"format\": 2," "\"format\": 2,\n  \"base\": true," based "${pack}")
  if(based STREQUAL pack)
    message(FATAL_ERROR "packs/${game}/icons.json: no \"format\": 2, to add \"base\" after")
  endif()
  # (The same line ends on Windows as elsewhere: the platforms' packages are joined into one.)
  file(CONFIGURE OUTPUT "${package}/assets/icon-glyphs/${game}/icons.json" CONTENT "${based}" @ONLY NEWLINE_STYLE UNIX)
  file(COPY packs/${game}/glyphs DESTINATION "${package}/assets/icon-glyphs/${game}")
  set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS packs/${game}/icons.json)
endforeach()
configure_file(core/THIRD_PARTY_NOTICES.md "${package}/LICENSE.THIRD_PARTY_NOTICES.md" COPYONLY)

enable_testing()
add_executable(icon_glyphs_test reader/icon_glyphs_test.cpp reader/icon_glyphs.cpp reader/icon_glyphs_picture.cpp)
target_compile_features(icon_glyphs_test PRIVATE cxx_std_17)
target_compile_definitions(icon_glyphs_test PRIVATE ICON_GLYPHS_TEST_PICTURE)
target_include_directories(icon_glyphs_test SYSTEM PRIVATE core/third_party)
add_test(NAME reader COMMAND icon_glyphs_test ${CMAKE_CURRENT_SOURCE_DIR}/examples)
add_executable(core_test core/core_test.cpp ${core})
target_compile_features(core_test PRIVATE cxx_std_17)
target_include_directories(core_test PRIVATE core reader)
target_include_directories(core_test SYSTEM PRIVATE core/third_party)
add_test(NAME core COMMAND core_test "${package}/assets")

# The mod template's CMakeLists.txt (find_package(OpenRACMod) and what is above it), and then the mod. src/ has two
# headers of this repository beside it: core/icon_glyphs_service.h and reader/icon_glyphs_types.h.
openrac_add_mod(quick_select_strip_2 MANIFEST openrac-mod.json SOURCES src/mod.cpp)
target_include_directories(quick_select_strip_2 PRIVATE src)

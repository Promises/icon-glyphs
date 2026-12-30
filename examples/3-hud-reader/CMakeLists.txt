# The mod template's CMakeLists.txt (find_package(OpenRACMod) and what is above it), and then the mod:
# the reader is two files more, copied to src/ with its headers; third_party/ has nanosvg and stb_image.
openrac_add_mod(quick_select_strip MANIFEST openrac-mod.json
                SOURCES src/mod.cpp src/icon_glyphs.cpp src/icon_glyphs_picture.cpp)
target_include_directories(quick_select_strip PRIVATE src src/third_party)

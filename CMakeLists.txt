cmake_minimum_required(VERSION 3.13)
project(cutelang C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT BUILD)
    set(BUILD release CACHE STRING "Choose debug or release" FORCE)
endif()

add_compile_options(-Wall -Wextra -g)

string(TOLOWER "${BUILD}" BUILD_LC)

if(BUILD_LC STREQUAL "debug")
    add_compile_options(-O0 -fsanitize=address -fno-omit-frame-pointer)
    add_link_options(-fsanitize=address)
    add_definitions(-DCT_CONF_DEBUG)
elseif(BUILD_LC STREQUAL "release" OR BUILD_LC STREQUAL "prod")
    add_compile_options(-O3)
endif()

add_executable(cute
    Engine/main/main.c
    Engine/core/engine.c
    Engine/core/exec.c
    Engine/core/context.c
    Engine/image/image.c
    Engine/objects/object.c
    Engine/objects/manager.c
    Engine/utils/utils.c
)

target_include_directories(cute PRIVATE Engine)
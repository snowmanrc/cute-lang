cmake_minimum_required(VERSION 3.13)
project(cutelang C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

if(NOT DEFINED BUILD)
    set(BUILD release CACHE STRING "Choose debug or release")
endif()

add_compile_options(-Wall -Wextra)

string(TOLOWER "${BUILD}" BUILD_LC)

if(BUILD_LC STREQUAL "debug")
    add_compile_options(-g)
    add_definitions(-DCT_CONF_DEBUG)
elseif(BUILD_LC STREQUAL "release")
    add_compile_options(-O3)
else()
    message(FATAL_ERROR "BUILD must be either debug or release")
endif()

add_executable(cute
    Engine/main/main.c
    Engine/core/engine.c
    Engine/core/exec.c
    Engine/core/context.c
    Engine/image/image.c
    Engine/objects/object.c
    Engine/objects/manager.c
    Engine/modules/module.c
    Engine/modules/console/console.c
    Engine/modules/console/backend.c
    Engine/utils/utils.c
)

target_include_directories(cute PRIVATE Engine)

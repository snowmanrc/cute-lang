from zero import *

C_STANDARD = Flags.gcc.std_c11

# Options

DEBUG = True if UserOptions.get("debug") == "true" else False

if DEBUG:
	print("Debug mode is on.") 

#  Configuration

build = Build()

build.compiler = "gcc"
build.directory = "build/zero"
build.export_compile_commands = True
build.arguments = Flags.gcc.Wall, Flags.gcc.Wextra


# Cute Engine
src = Path("Engine")

cute = Executable()

cute.headers.private = src

cute.source = Source(

	src / "main" / "main.c",

	src / "image" / "image.c",

	src / "utils" / "utils.c",

	src / "core" / "engine.c",
	src / "core" / "exec.c",
	src / "core" / "context.c",


	src / "objects" / "manager.c",
	src / "objects" / "struct.c",
	src / "objects" / "bytes.c",

	src / "modules" / "module.c",

	src / "modules" / "console" / "console.c",
	src / "modules" / "console" / "backend.c",
)

if DEBUG:
	cute.arguments = Flags.gcc.g, Flags.Macro("CT_CONF_DEBUG"), C_STANDARD
else:
	cute.arguments = C_STANDARD, Flags.gcc.O3

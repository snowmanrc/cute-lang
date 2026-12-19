from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent


def run(command: list[str], description: str) -> None:
	print(description, flush=True)
	try:
		subprocess.run(command, cwd=PROJECT_DIR, check=True)
	except FileNotFoundError:
		print(f"install.py: required command not found: {command[0]}", file=sys.stderr)
		sys.exit(1)
	except subprocess.CalledProcessError as error:
		sys.exit(error.returncode)


def install_launcher(target: Path, link: Path) -> None:
	if os.name == "nt":
		cmd_path = link.with_suffix(".cmd")
		cmd_path.write_text(f'@echo off\r\n"{target}" %*\r\n', encoding="utf-8")
		return

	if link.exists() or link.is_symlink():
		link.unlink()
	link.symlink_to(target)


def main() -> None:
	parser = argparse.ArgumentParser(description="Set up the Cute Lang development toolchain.")
	parser.add_argument(
		"--build-system",
		choices=("cmake", "zero"),
		help="engine build system to use (prompts when omitted)",
	)
	args = parser.parse_args()
	build_system = args.build_system
	if build_system is None:
		try:
			choice = input("Build system [cmake/zero] (cmake): ").strip().lower()
		except EOFError:
			choice = ""
		build_system = choice or "cmake"
		if build_system not in ("cmake", "zero"):
			parser.error("build system must be 'cmake' or 'zero'")

	if shutil.which("uv") is None:
		print("install.py: uv is required to set up the Python compiler environment.", file=sys.stderr)
		sys.exit(1)
	if build_system == "cmake" and shutil.which("cmake") is None:
		print("install.py: cmake is required for the selected build system.", file=sys.stderr)
		sys.exit(1)

	uv_sync = ["uv", "sync"]
	if build_system == "zero":
		uv_sync.extend(("--extra", "zero-build"))
	run(uv_sync, "Setting up the compiler environment...")

	if build_system == "cmake":
		cmake_build_dir = PROJECT_DIR / "build" / "cmake"
		run(
			["cmake", "-S", ".", "-B", str(cmake_build_dir), "-DBUILD=release"],
			"Configuring the engine with CMake...",
		)
		run(["cmake", "--build", str(cmake_build_dir), "--config", "Release"], "Building the engine...")
	else:
		run(["uv", "run", "zero", "make"], "Building the engine with zero-build...")

	if os.name == "nt":
		compiler = PROJECT_DIR / ".venv" / "Scripts" / "cutelang.exe"
		vm_candidates = (
			PROJECT_DIR / "build" / "zero" / "bin" / "cute.exe",
			PROJECT_DIR / "build" / "cmake" / "cute.exe",
			PROJECT_DIR / "build" / "cmake" / "Release" / "cute.exe",
		)
	else:
		compiler = PROJECT_DIR / ".venv" / "bin" / "cutelang"
		vm_candidates = (
			PROJECT_DIR / "build" / "zero" / "bin" / "cute",
			PROJECT_DIR / "build" / "cmake" / "cute",
		)
	vm = next((path for path in vm_candidates if path.is_file()), vm_candidates[0])

	for executable in (compiler, vm):
		if not executable.is_file():
			print(f"install.py: executable not found: {executable}", file=sys.stderr)
			sys.exit(1)

	bin_dir = PROJECT_DIR / "bin"
	bin_dir.mkdir(exist_ok=True)
	install_launcher(compiler, bin_dir / "cutelang")
	install_launcher(vm, bin_dir / "cute")

	print(f"\nCute Lang is ready. Add this directory to PATH to use the commands:\n{bin_dir}")


if __name__ == "__main__":
	main()

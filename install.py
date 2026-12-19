from __future__ import annotations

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
	if shutil.which("uv") is None:
		print("install.py: uv is required to set up the Python compiler environment.", file=sys.stderr)
		sys.exit(1)
	if shutil.which("zero") is None:
		print("install.py: zero-build (the 'zero' command) is required to build the VM.", file=sys.stderr)
		sys.exit(1)

	run(["uv", "sync"], "Setting up the compiler environment...")
	run(["zero", "make"], "Building the engine...")

	if os.name == "nt":
		compiler = PROJECT_DIR / ".venv" / "Scripts" / "cutelang.exe"
		vm = PROJECT_DIR / ".build" / "bin" / "cute.exe"
	else:
		compiler = PROJECT_DIR / ".venv" / "bin" / "cutelang"
		vm = PROJECT_DIR / ".build" / "bin" / "cute"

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

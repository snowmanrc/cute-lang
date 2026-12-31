# Installing Cute

The project is in it's 'infant' stage so no proper installation methods exist. 

## From Repository

### Clone

First clone the repository using `git clone`.
```bash
git clone https://github.com/snowmanrc/cute-lang.git
```

or using `ssh`:

```bash
git clone git@github.com:snowmanrc/cute-lang.git
```

### Install via Script

Run the installer from the repository root. It sets up the compiler's virtual environment, builds the engine, and creates `bin/cutelang` and `bin/cute` launchers. Choose CMake or zero-build interactively, or pass `--build-system`.

```bash
python install.py
# or
python install.py --build-system cmake
python install.py --build-system zero
```

The default CMake build uses `build/cmake/`. zero-build is an optional Python extra and uses `build/zero/`. Selecting it installs the extra in the project environment. Add the repository's `bin/` directory to `PATH` to run the commands.

### Building the Engine Manually

It is essential that either `gcc` or `clang` is used to compile the engine.

```bash
cmake -S . -B build/cmake -DBUILD=release
cmake --build build/cmake --config Release
```
or using zero-build (install it with `uv sync --extra zero-build`):

```bash
uv run zero make
```

### Setting up the Compiler Manually

The current compiler implementation is in `python`, so no building is required. The recommended package manager is `uv`.

```bash
uv sync
uv run cutelang
```

or using `pip` (after creating a `.venv`):

```bash
pip install .
```

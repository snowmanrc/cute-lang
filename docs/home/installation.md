# Installing Cute

The project is in it's 'infant' stage so no proper installation methods exist. 

## From Repository

### Clone

First clone the repository using `git clone`.
```bash
git clone https://github.com/snowmanrc/cute-lang.git
# or using ssh
git clone git@github.com:snowmanrc/cute-lang.git
```

### Building the Engine
The build system used for the engine is `CMake` or my own build system `zero-build`.
The configuration of both is the same so either would compile the engine correctly.

It is essential that either `gcc` or `clang` is used to compile the engine.

```bash
cmake -B build -DBUILD=X # X is either "debug" or "release"
cmake --build build --config=X
# executable 'cute'
```
or using `zero-build`:

```bash
zero make
```

### Setting up the Compiler
The current compiler implementation is in `python`, so no building is required. The recommended package manager is `uv`.

```bash
uv sync
uv run cutelang
```

or using `pip` (after creating a `.venv`):

```bash
pip install .
```

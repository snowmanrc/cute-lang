
# The *Cute* Project

### Overview

`Cute` is a little statically typed, register based and garbage collected programming language that gets compiled to its own instruction set which is executed by a runtime.

### Defintions

The `Cute` project defines and implements:

1. *Language Spec*: How the language works and what should be expected. How `.ct` files should be arranged.
2. *Instruction Set*: The low level and feature-ful instruction set
3. *Image*: `.cute` file which contains the instructions and other details about the program.
4. *Compiler*: Program that compiles `.ct` source files instructions.
5. *Engine*: Program which executes image files.


### Toolchain Pipeline
```
Source Code (.ct)
		|
	    v
┌────────────────────┐
│    Cute Compiler   │  (Compiling code file/s to a single image file)
└────────────────────┘
		|
		v
Executable Image (.cute)
		|
		v
┌────────────────────┐
│    Cute Engine     │  (Executing image file)
└────────────────────┘
```


### Project Structure

The structure of this repository.

``` bash
.
├── Compiler # Main Cute Compiler
│   ├── lexing  # converts source code into tokens
│   ├── parsing # parses tokens to construct an ast
│   ├── loading # manages lexer and parser calls to make an ast for multiple files
│   ├── resolution # name resolution and operation resolution
│   ├── checking # type checking
│   ├── codegen # converting AST to bytecode
│   ├── imagen # writing and managing the image
│   └── orchestrating # sets up and calls everything
│
├── Engine # Main Engine Source Code
│   ├── common # common headers needed throughout the engine
│   ├── core # heart of the runtime
│   ├── image # image loading and management
│   ├── objects # objects subsystem, gc, object defintions and manager
│   ├── utils # small utils needed in the engine
│   └── main # entry point of the engine
│
├── dev # Place for testing
│
├── editor # tooling for editors
│
└── docs # Documentation
	├── engine-* # engine, instruction set, and image format
	├── language-* # language guide
	├── compiler-* # compiler documentation
	└── development-* # plans and design records
```

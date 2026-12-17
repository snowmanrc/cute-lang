### Project Structure

The structure of the project. Might not be in sync with the repository.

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
	├── engine-** # engine, instruction set, and image format
	├── language-** # language guide
	├── compiler-** # compiler documentation
	└── development-** # plans and design records
```

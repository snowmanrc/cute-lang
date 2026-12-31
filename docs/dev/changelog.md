# Changelog

## v0.1.0 | 24-12-2026

### Language

+ Variables
+ Binary Operations ` + - * / % | & || && < > <= >= == != `
+ Unary Operations ` ! - ~ `
+ Conditionals `if`, `else`, `else if`
+ Control `For` `While`
+ Functions
+ Namespaces
+ Casts using `as`
+ `__builtin__` escape hatch.

### Standard Library

+ `builtin` unit for complex engine operations.
+ `string` unit for basic string creation
+ `console` unit for IO

### Compiler

+ Compiler implemented in `python`
+ Compiles `.ct` files to `.cute` files.
+ Supports very basic file loading for multi-file programs.
+ Complete pipeline:
```
Lexing -> Parsing -> Loading -> Resolution -> Checking  -> Codegen
```

### Engine

+ Register based runtime with token threaded execution
+ Over 77 different instructions supported.
+ Completely typeless other than object book keeping.
+ Object allocation with two kinds object: `Slots` and `Bytes`
+ Fully automatic garbage collection.

## Unreleased

+ All statements are now expressions
+ Namespaced `loads`



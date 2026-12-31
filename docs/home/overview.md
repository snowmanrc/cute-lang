# The Cute Project

## Overview

`Cute` is a little statically typed, register based and garbage collected programming language that gets compiled to its own instruction set which is executed by a runtime.

## Defintions

The `Cute` project defines and implements:

1. **Language Spec**: How the language works and what should be expected. How `.ct` files should be arranged.
2. **Instruction Set**: The low level and feature-ful instruction set
3. **Image**: `.cute` file which contains the instructions and other details about the program.
4. **Compiler**: Program that compiles `.ct` source files instructions.
5. **Engine**: Program which executes image files.

## Toolchain Pipeline

A `cute` program follows the given toolchain pipeline.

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

## Getting Started

+ Install `cute-lang`: [Installation](installation.md)
+ Language Reference (learn about the language here): [Reference](../language/reference.md)
+ Info related to development: [Development](../dev/project.md) 

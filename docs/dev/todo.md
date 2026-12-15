## TODO

A list of stuff to do.

### Language & Compiler

- <del>Rename containers to structs</del>
- <del>Seperated codegen and imagen</del>
- <del>Refactor the codegen</del>
- <del>Add Typecasting</del>
- <del>Add binary operation implementations for other types</del>
- Add implicit typecasting for assignement? so `let u: float = 12` automatically gets converted to float.
- <del>Add unary operations</del>
- Add datablobs
    - "hello world" is of type datablob[char] and the compiler will emit instructions to create it at runtime
    - [1, 2, 3, 4] is the same but of type datablob[int]
    - these will lay the foundation for later objects
- Add object creation, access, methods. basically everything
- Add namespaces
- Add multiple file loading
- Add generics


### Engine
- Add a console module
- Add a file module
- Ability to load n bytes from the data section directly into a container
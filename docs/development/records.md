## Record 01 | 12/12/2026

`Compiler written in Python`

I want to make the compiler in **cute-lang** itself as soon as possible. 
I used Python so I can quickly iterate over the design choices and get done with the prototype of the language.

## Record 02 | 12/12/2026

`Object Resize instruction removed from Engine`

It was removed because that offered more advantages:
1. Object data could be inlined directly inside object header saving up on allocation call. This was not possible before since object data resizing could have moved the pointer.
2. It makes the object manager (allocator and gc in the future) much more easier to manage.
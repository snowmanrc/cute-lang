## 12-12-2026 | Record 01 

`Compiler written in Python`

I want to make the compiler in **cute-lang** itself as soon as possible. 
I used Python so I can quickly iterate over the design choices and get done with the prototype of the language.

## 12-12-2026 | Record 02

`Object Resize instruction removed from Engine`

It was removed because that offered more advantages:

1. Object data could be inlined directly inside object header saving up on allocation call. This was not possible before since object data resizing could have moved the pointer.
2. It makes the object manager (allocator and gc in the future) much more easier to manage.

## 16-12-2026 | Record 03

`Global Object Manager instead of Per-Context`

If each context has its own global manager, it introduces several complexities:

1. Objects shared between contexts will be difficult to track.
2. An object owned by a different manager must not be collected by another object manager, this introduces tracking the manager of each object.

A global object manager fixes this by:

1. Being the only source of truth for objects
2. The manager can safely collect objects without worrying about ownership


## 18-12-2026 | Record 04

`Introduction of the 'text' object`

The following section defines the `text object`. A format for runtime module functions to receive string arguments. This is 
otherwise impossible (or awkward) to have in the runtime.

A `text object` has the first u64 (8 bytes or basically the first slot) be the length of the string, followed by that number of bytes.

```
[ 8 Bytes ] [ N Bytes ]
length + data
```

This is created so:

1. Runtime can use strings without having to implement them.
2. Console, File and all other modules that require strings now have a unified interface.


## 24-12-2026 | Record 05

`Removal of the 'text' object and New object kinds`

The `text object` convention was removed because of its brittle nature. 

Instead, object kinds were introduced.

1. Slots Object: The basic/normal object type. Holds atoms and their type. Is the only object kind that can be internally scanned by the GC.
2. Bytes Object: The byte manipulation object. Fixed size capacity and resizeable length. This is introduced to replace the text object.
3. Special/Opaque Obejct: Object kind for handles like file, socket etc. Later on, these objects may get a destructor.


## 31-12-2026 | Record 06

`Conversions of all statements to expressions`

All statements including `if`, `while`, `for` and `{}` blocks were converted to expressions.
This was primarily done because:

1. I was feeling like it.
2. It made it more flexible and "easy" to have more neat and clean expressions.

```js
let b = true
let x: int = if b { 100 } else { 200 } 
```

Though, I will agree, the feature is really only useful for the `if` expressions and not really useful for the other statement-turned-expressions.
This _could_ have been implemented by just introducing the ternary operator. But I'd let it stick.
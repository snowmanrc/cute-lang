
# The *Cute* Lang

`cute-lang` or simply `cute` is a statically-typed, garbage-collected and bytecode-based language.

## Features (Planned/Present)

1. Statically typed with strong type inference.
2. Garbage collected objects and automatic memory allocation.
3. Source code compiled into bytecode which is executed by a custom runtime.
4. Procedural language with simple objects.
5. Simple objects with members, methods and single parent inheritance.

## Spec

### Variables

Variables are declared with the `let` keyword.
```c
let NAME: TYPE

let num: int
let flag: bool
```
Variables can be assigned with the `=` operator.
```c
let flag: bool = false

flag = true
```

### Operators

Supported binary operators:
1. Arithmetic (+, -, *, /)
2. Logical (&&, ||)
3. Bitwise (&, |, ^)
4. Comparison (==, !=, <, >, <=, >=)

Supported unary operators:
1. Arithmetic (-)
2. Logical (!)
3. Bitwise (~)


### Conditionals

Conditionals can be made with the `if` and `else` keywords
```c
if CONDITION {
    ...
}

let num: int

if a {
    num = 0
}
else if b {
    num = 1
}
else {
    num = 3
}
```

### Loops

Loops can be made with the `while` and `for` keywords.
```c
while CONDITION {
    ...
}

while flag {
    num = num + 1
}
```
```c
for INIT, CONDITION, STEP {

}

for let i = 0, i < 10, i = i + 1 {
    num = num + i
}
```

### Functions

Functions are declared with the `func` keyword.
```c
func NAME(PARAMETER: TYPE, ...) -> TYPE {
    ...
}

func sqaure(x: int) -> int {
    return x * x
}

func factorial(x: int) -> int {
    if x {
        return x * factorial(x - 1)
    }
    return 1
}
```
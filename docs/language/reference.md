# Cute Lang Reference

The document includes comprehensive information about the `cute` language. Use this as a reference sheet because it either 1) Most accurately describes whatever feature the compiler implements or 2) Defines features that compiler should implement.


## Variables and Types

Variables are declared with the `let` keyword.

```js
let NAME: TYPE
let NAME: TYPE = VALUE
let NAME = VALUE
```

Either the type or the initial value must be provided. When a value is provided without a type, the compiler infers the variable's type from that value.

```js
let age: int = 10
let ready = true
let letter = 'a'
let height: float
```

Variables can be assigned after they are declared. The assigned value must have the same type as the variable.

```js
let ready: bool = false
ready = true
```

### Types

The language has these builtin types:

+ `int`: Signed integer
+ `uint`: Unsigned integer
+ `float`: Floating point number.
+ `bool`: Boolean, either `true` or `false`.
+ `char`: A single ASCII character.
+ `object`: Object reference.
+ `none`: None type.

Integer literals use the `int` type by default. Hexadecimal literals start with `0x`, binary literals start with `0b`, and floating point literals contain a decimal point.

```js
let decimal = 42 // int
let hexadecimal = 0x2a // int
let binary = 0b101010 // int
let fraction = 3.14 // float
```

### Type casts

Use `as` to explicitly convert a value to another type.

```js
let ratio = 10 as float // ratio is of 'float' type
```

Only conversions supported by the compiler can be used. A cast does not make every pair of types compatible.

## Operators and Expressions

Expressions can use parentheses to control evaluation order.

```js
let result = (2 + 3) * 4
```

### Assignment

The `=` operator assigns a value to a variable. The left side must be a variable, and both sides must have the same type.

```js
let count = 1
count = count + 1
```

### Arithmetic operators

Arithmetic operators work on values of the same numeric type (`int`, `uint`, or `float`). Nothing is implicitly casted so `as` should be used.

+ `+`: Addition
+ `-`: Subtraction or numeric negation
+ `*`: Multiplication
+ `/`: Division
+ `%`: Remainder

```js
let total = 8 + 2
let remainder = total % 3
let negative = -total
```

### Comparison operators

Comparisons take two values of the same type and produce a `bool`.

+ `==`: Equal
+ `!=`: Not equal
+ `<`: Less than
+ `>`: Greater than
+ `<=`: Less than or equal
+ `>=`: Greater than or equal

```js
let is_adult = age >= 18 // is_adult is a 'bool'
```

### Logical operators

Logical operators work on `bool` values and produce a `bool`.

+ `&&`: Logical AND
+ `||`: Logical OR
+ `!`: Logical NOT

```js
let can_enter = ready && is_adult
let should_wait = !ready || !is_adult
```

### Bitwise operators

Bitwise operators work on integer values.

+ `&`: Bitwise AND
+ `|`: Bitwise OR
+ `^`: Bitwise XOR; when used as a unary operator, bitwise NOT
+ `<<`: Shift left
+ `>>`: Shift right

```js
let flags = 0b0101 | 0b0010
let masked = flags & 0b0011
let inverted = ^flags
```

## Control Flow

### Conditionals

Use `if` to run a block when its condition is `true`. Conditions must have type `bool`. An optional `else` block runs when the condition is `false`. `else if` is written by placing another `if` after `else`.

```js
if ready {
    start()
} else if waiting {
    wait()
} else {
    stop()
}
```

### While loops

A `while` loop checks its boolean condition before each iteration. It stops when the condition becomes `false`.

```js
let count = 0
while count < 10 {
    count = count + 1
}
// count = 10
```

### For loops

A `for` loop has an initializer, a boolean condition, and a step expression, separated by commas. The initializer runs once. The condition is checked before each iteration, and the step runs after each iteration. The standard yadda yadda.

```js
for let i = 0, i < 10, i = i + 1 {
    count = count + i
}
```

## Functions

Functions are declared with the `func` keyword. Every parameter and return type must be specified. Function bodies are enclosed in braces.

```js
func NAME(PARAMETER: TYPE, ...) -> TYPE {
    ...
}
```

Call a function by writing its name followed by arguments in parentheses.

```js
func square(x: int) -> int {
    return x * x
}

func factorial(x: int) -> int {
    if x > 1 {
        return x * factorial(x - 1)
    }
    return 1
}

func main() -> none {
    let value = square(4) // value is 'int' and 16 
    return
}
```

Use `return` with a value to return that value, or without a value to return from a `none` function.

> **Note: Program Entrypoint**
>
> A `main` function is required as an entry point for the program.
> The `main` function must have the same exact scheme as the one in the above example.
> A `return` from the `main` function exits the program.

## Comments

Single-line comments start with `//`. Multiline comments are enclosed by `///` markers.

```js
// This is a single-line comment.

/// This comment can
span multiple lines.
///
```

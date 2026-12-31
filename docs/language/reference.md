# Cute Lang Reference

The document includes comprehensive information about the `cute` language. Use this as a reference sheet because it either: 

1. Most accurately describes whatever feature the compiler implements OR
2. Defines features that compiler should implement.

## Comments

Single-line comments start with `//`. Multiline comments are enclosed by `///` markers.

```
// This is a single-line comment.

/// This comment can
span multiple lines.
///
```

## Variables and Types
Variables are declared with the `let` keyword.

```js
let NAME: TYPE
let NAME: TYPE = VALUE
let NAME = VALUE
```

Either the type or the initial value must be provided. When a value is provided without a type, the compiler infers the variable's type from that value. If neither the type nor a value is provided, then the variable can not be declared.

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

### Core Types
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
### Literals
The language also has several literal types.

```js
122        // int
12.4       // float
0b1010     // binary
0xA2B      // hex
true false // boolean
'c'        // char
"Hello"    // string
```

## Operators and Simple Expressions

**Everything** in `cute-lang` is an expression including the simple expressions and the complex control flow structures. Expressions can be grouped by `()` for specific order.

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

Comparisons take two values of the same type and produce a `bool`. For now, these only work on numerical types.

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
let inverted = ~flags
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

Since, everything is an expression, `if` blocks are also expressions, they resolve to the expression of the block executed (which is the last expression resolved in the block).
```js
let x: int = if sqaured { y * y } else { y }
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

It resolves the expression of the block on the last iteration.
### For loops

A `for` loop has an initializer, a boolean condition, and a step expression, separated by commas. The initializer runs once. The condition is checked before each iteration, and the step runs after each iteration. The standard yadda yadda.

```js
for let i = 0, i < 10, i = i + 1 {
    count = count + i
}
```

It resolves the expression of the block on the last iteration.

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

Recursion is also possible as shown in the `factorial` function.

For now, functions are not first-class i.e. they can not be called dynamically, even though the runtime supports this. This 

> **Note: Program Entry Point**
>
> A `main` function is required as an entry point for the program.
```js
func main() -> none {
	...
}
```
> A `return` from the `main` function exits the program.

## Namespace
A namespace can be used to group up definitions and avoid name collision. Declare a namespace using the `namespace` keyword.

```swift
namespace math {
	
	func pow(x: int, y: int) -> int {
		// ignore the implementation :D
		let z: int = 1
		let i = 0
		while i < y {
			z = z * x
			i = i + 1
		}
		return z
	}
}


func main() -> none {
	let a = math::pow(2, 3) // a = 6
	return
}
```

Members are accessed using the `::` namespace access operator.

## Loading Files
Multiple source files can be included using the `@load` directive (More on directives later).

```js
@load "app/ui"
```

The above directive would load the contents of `app/ui.ct` directly into the current namespace. Note that this load is only symbolic and not literal, so you don't have to worry about redefinition problems.

Note that the loads are also not transitive. If `A` loads `B` and `B` load `C`, `A` can NOT access the contents of `C` but only the things that `B` explicitly defines. This was done to prevent namespace pollution.

The above directive also dumps all contents of `app/ui.ct` directly into the file that loaded it. To prevent namespace pollution, pair it with `as`

```js
@load "app/ui" as ui
```

Now the contents of the file are only accessible through the `ui` namespace.

## Scopes & Order of Definition

The language also scoping for variables, functions and other definitions. Entities with the same name can exist as long as they are in different scopes. Scopes almost always start and end in `{}`.

Variables can be shadowed. Variables can also only be used after they are defined.

```swift
func main() -> none {
	
	// -- use before definition
	
	square(u) // error: u is undefined
	let u = 10
	
	
	// -- declaring inside a scope
	
	if true {
		let a = 1
	}
	
	let b = a // error, a doesn't exist in the current scope!
	
	
	// -- shadowing a variable
	
	let x: int = 23
	
	while true {
		let x: bool = false // variables can be shadowed
	}
	
	let y = x // y is an int and 23
}
```

Namespaces let functions share a name. Inside a namespace, a plain name refers to that namespace's function first.

```swift

func square(x: int) -> int {
	...
}

namespace math {
	// fine!
	func square(x: int) -> int {
		...
	}
	
	// using square inside math would refer to math::square
	
}

namespace meth {
	// also fine!
	func square(x: int) -> int {
		...
	}
	
	// using square inside meth would refer to meth::square
}

// using square here would refer to the top square

```

The only difference being that *a function can be used before its defined as long as it IS defined.*

```swift

func main() -> none {
	let y = square(10)
	return
}

// totally fine that it is defined later! the language finds it
func square(x: int) -> int {
	...
}
```

# Cute Lang (,,>_<,,)

A cute little statically typed, register-based, garbage-collected language that compiles to its own instruction set and runs on its own runtime.

## Documentation

**[Visit the Documentation Website!](https://snowmanrc.github.io/cute-lang/)**

For specifics:
+ **[Installation](https://snowmanrc.github.io/cute-lang/home/installation/)**
+ **[Language Reference](https://snowmanrc.github.io/cute-lang/language/reference/)**
+ **[ChangeLog](https://snowmanrc.github.io/cute-lang/dev/changelog/)**

## Overview

```swift
// Declare a function

func factorial(x: int) -> int {
    if x > 0 {
        return x * factorial(x - 1) // woah... recursion.
    }
    return 1
}

// Entry Point
func main() {
    factorial(5)
    return
}
```

```sh
cutelang demo.ct demo.cute # compile demo.ct to demo.cute
cute demo.cute # run demo.cute
```

```sh
# output
120
```

# Cute Lang (,,>_<,,)

A cute little statically typed, register-based, garbage-collected language that compiles to its own instruction set and runs on its own runtime.

**[Visit the Documentation Website!](https://snowmanrc.github.io/cute-lang/)**

## Quick look

```c
func factorial(x: int) -> int {
    if x > 0 {
        return x * factorial(x - 1)
    }
    return 1
}

func main() {
    factorial(5)
    return
}
```

```sh
python -m Compiler demo.ct
cute demo.cute
```
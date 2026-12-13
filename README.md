
<h1 align="center">Cute (,,>﹏<,,)</h1>

A cute little statically typed, register-based, garbage-collected language that compiles to its own instruction set and runs on its own runtime.

**[Read the docs →](https://snowmanrc.github.io/cute-lang/)**

## Quick look

```c
func factorial(x: int) -> int {
	if x > 0 {
		return x * factorial(x - 1)
	}
	return 1
}

func main() {
	print(factorial(5))
}
```

```
python -m Compiler demo.ct
cute demo.cute
```

## Learn more

- [Getting started](https://snowmanrc.github.io/cute-lang/)
- [Language reference](https://snowmanrc.github.io/cute-lang/)
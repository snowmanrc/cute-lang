
<h1 align="center">Cute (,,>﹏<,,)</h1>

`Cute` is a cute little language that I am working on.

`Cute` is a little statically typed, register based and garbage collected programming language that gets compiled to its own instruction set which is executed by a runtime.

### Sample

Make a `demo.ct` file in your project. Write the following code in it.

```c

func exit(code: int) {
	__builtin__ instr halt code
}

func print(x: int) {
	__builtin__ out int x
	return
}

func factorial(x: int) -> int {
	if x > 0 {
		return x * factorial(x - 1)
	}
	return 1
}

func main() { 
	let z: int = 5
	let f: int = factorial(z)
	print(f)
	exit(0)
}
```

Then compile the file using:
```bash
python -m Compiler demo.ct
```

This will output a `demo.cute` file. Simply run that file using the runtime.
```bash
cute demo.cute
# output: [ int 120 ]
```

### Documentation

More detailed description is given in `docs/` 
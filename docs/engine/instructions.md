
# Cute Instruction Set

The cute instruction set defines the following listed instruction. Each instruction's assembler representation and its implementation in the engine is also listed.
Each `$x` represents a slot. `immX`, where X is a number, represents immediate bytes encoded directly in the bytecode. For example, `imm32` represents four consecutive bytes.

---

### null `0x00`
Engine Repr: *CT_INSTR_NULL*

```
null
```
Does absolutely nothing. Can be used as safe compiler placeholders. The engine can be configured to fail on null instructions as well.

---

### halt `0x01`
Engine Repr: *CT_INSTR_HALT*

```
halt $x
```
Causes the engine to halt. The value in `$x` becomes the exit code.

---

### out `0x02`
Engine Repr: *CT_INSTR_OUT*

```
out imm8 $x
```
Outputs the current value of the referred slot. The first byte holds the format and can be:
- 0 : binary
- 1 : hexadecimal
- 2 : int
- 3 : unsigned int (uint)
- 4 : float
- 5 : bool
- 6 : char
- 7 : object
- _ : defaults to hexadecimal

This is mostly for debugging.

---

### mov `0x20`
Engine Repr: *CT_INSTR_MOV*

```
mov $x $y // $y -> $x
```
Moves (or rather copies) data from $y to $x.

---

### loadi16 `0x21`
Engine Repr: *CT_INSTR_LOAD_I16*

```
loadi16 $x imm16 // imm16 -> $x
```
Reads an i16 and writes the value to `$x`.

---

### loadi32 `0x22`
Engine Repr: *CT_INSTR_LOAD_I32*

```
loadi32 $x imm32 // imm32 -> $x
```
Reads an int and writes the value to $x.

---

### loadu32 `0x23`
Engine Repr: *CT_INSTR_LOAD_U32*

```
loadu32 $x imm32 // imm32 -> $x
```
Reads an uint and writes the value to $x.

---

### loadf32 `0x24`
Engine Repr: *CT_INSTR_LOAD_F32*

```
loadf32 $x imm32 // imm32 -> $x
```
Reads an int and writes the value to $x.

---

### loadbyte `0x25`
Engine Repr: *CT_INSTR_LOAD_BYTE*

```
loadbyte $x imm8 // imm8 -> $x
```
Reads a single byte and writes the value to $x.

---

### loadi64 `0x26`
Engine Repr: *CT_INSTR_LOAD_I64*

```
loadi64 $x imm64 // imm64 -> $x
```
Reads an i64 immediate from the instruction stream and writes it to `$x`.

---

### loadu64 `0x27`
Engine Repr: *CT_INSTR_LOAD_U64*

```
loadu64 $x imm64 // imm64 -> $x
```
Reads a u64 immediate from the instruction stream and writes it to `$x`.

---

### loadf64 `0x28`
Engine Repr: *CT_INSTR_LOAD_F64*

```
loadf64 $x imm64 // imm64 -> $x
```
Reads an f64 immediate from the instruction stream and writes it to `$x`.

---

### i2f `0x2A`
Engine Repr: *CT_INSTR_CAST_I2F*

```
i2f $x $y
```
Casts an int from $y to a float to $x. Casts normally, never fails.

---

### f2i `0x2B`
Engine Repr: *CT_INSTR_CAST_F2I*

```
f2i $x $y
```
Casts a float from $y to an int to $x. Fails to cast the float if it exceeds the size of an int or is nan/inf.

---

### u2f `0x2C`
Engine Repr: *CT_INSTR_CAST_U2F*

```
u2f $x $y
```
Casts an uint from $y to a float to $x. Never fails.

---

### f2u `0x2D`
Engine Repr: *CT_INSTR_CAST_F2U*

```
f2u $x $y
```
Casts a float from $y to an uint to $x. Fails to cast the float if it exceeds the size of an uint or is nan/inf.

---

### addi `0x30`
Engine Repr: *CT_INSTR_ADDI*

### subi `0x31`
Engine Repr: *CT_INSTR_SUBI*

### muli `0x32`
Engine Repr: *CT_INSTR_MULI*

### divi `0x33`
Engine Repr: *CT_INSTR_DIVI*

### modi `0x34`
Engine Repr: *CT_INSTR_MODI*

### negi `0x35`
Engine Repr: *CT_INSTR_NEGI*

### absi `0x36`
Engine Repr: *CT_INSTR_ABSI*

### divu `0x37`
Engine Repr: *CT_INSTR_DIVU*

### modu `0x38`
Engine Repr: *CT_INSTR_MODU*

### inc `0x3A`
Engine Repr: *CT_INSTR_INC*

### dec `0x3B`
Engine Repr: *CT_INSTR_DEC*

### addf `0x50`
Engine Repr: *CT_INSTR_ADDF*

### subf `0x51`
Engine Repr: *CT_INSTR_SUBF*

### mulf `0x52`
Engine Repr: *CT_INSTR_MULF*

### divf `0x53`
Engine Repr: *CT_INSTR_DIVF*

### negf `0x54`
Engine Repr: *CT_INSTR_NEGF*

### absf `0x55`
Engine Repr: *CT_INSTR_ABSF*

### and `0x60`
Engine Repr: *CT_INSTR_LOGIC_AND*

### or `0x61`
Engine Repr: *CT_INSTR_LOGIC_OR*

### not `0x62`
Engine Repr: *CT_INSTR_LOGIC_NOT*

### xor `0x63`
Engine Repr: *CT_INSTR_LOGIC_XOR*

### band `0x70`
Engine Repr: *CT_INSTR_BIT_AND*

### bor `0x71`
Engine Repr: *CT_INSTR_BIT_OR*

### not `0x73`
Engine Repr: *CT_INSTR_BIT_NOT*

### bxor `0x74`
Engine Repr: *CT_INSTR_BIT_XOR*

### bshl `0x75`
Engine Repr: *CT_INSTR_BIT_SHL*

### bshr `0x76`
Engine Repr: *CT_INSTR_BIT_SHR*

### bshra `0x77`
Engine Repr: *CT_INSTR_BIT_SHRA*

--- 

All the above instructions are similar. They include arithmetic, logic and bitwise operations. They do not check types but do overwrite if the slot holds an `object` atom.

Above operations are either unary:
```
unary $x $y // $y -> $x
```
or binary:
```
binary $x $y $z // $y * $z -> $x
```
In both cases, $x is the destination slot.

---

### cmpi `0x80`
Engine Repr: *CT_INSTR_CMPI*

### cmpu `0x81`
Engine Repr: *CT_INSTR_CMPU*

### cmpf `0x82`
Engine Repr: *CT_INSTR_CMPF*

---

Compares two values.
```
cmp $x $y // $x - $y
```
No destination slot for the cmp instructions because the result is stored in a hidden flag.
To make use of this result, either one of the cmp resolvers should be used which turn the flag into a boolean value or the one of the jump instructions which read from the flag directly.

---

### eq `0x90`
Engine Repr: *CT_INSTR_EQ*

### neq `0x91`
Engine Repr: *CT_INSTR_NOT_EQ*

### lt `0x92`
Engine Repr: *CT_INSTR_LESS*

### lteq `0x93`
Engine Repr: *CT_INSTR_LESS_EQ*

### gt `0x94`
Engine Repr: *CT_INSTR_GREATER*

### gteq `0x95`
Engine Repr: *CT_INSTR_GREATER_EQ*

---
Turns the cmp flag into a boolean value.
```
cmp-resolver $x
```
Where $x now stores the cmp flag represented as a boolean value.

---

### jmp `0xA0`
Engine Repr: *CT_INSTR_JMP*

```
jmp imm32
```
Makes an unconditional jump by changing the program counter by the signed `imm32` offset.

---

### jmpeq `0xA1`
Engine Repr: *CT_INSTR_JMP_EQ*

### jmpne `0xA2`
Engine Repr: *CT_INSTR_JMP_NE*

### jmpgt `0xA3`
Engine Repr: *CT_INSTR_JMP_GT*

### jmpge `0xA4`
Engine Repr: *CT_INSTR_JMP_GE*

### jmplt `0xA5`
Engine Repr: *CT_INSTR_JMP_LT*

### jmple `0xA6`
Engine Repr: *CT_INSTR_JMP_LE*

--- 

Makes a conditional jump by reading from the comparison flag directly.
```
jmp imm32
```

---

### jmpif `0xA7`
Engine Repr: *CT_INSTR_JMP_IF*

### jmpifn `0xA8`
Engine Repr: *CT_INSTR_JMP_IFNOT*

---

Reads a boolean value from a slot and jumps depending on its value.
```
jmp $x imm32
```

---


### call `0xB0`
Engine Repr: *CT_INSTR_CALL*

Call a procedure.
```
call $x $y $z // procedures[$x]($y...) -> $z
```
The slot $x holds the id of the procedure to be called.

The slot $y indicates the starting slot from which the arguments are read. 
For example, if a procedure requires 5 arguments and $y is $10, then the values of $10-$14 will be passed to the procedure. 

The slot $z indicates the slot to which the return value of the called procedure should be written.

Each procedure has its own 256 slots.

--- 

### ret `0xB1`
Engine Repr: *CT_INSTR_RETURN*

Return from a procedure to the caller. Implicitly returns 0 back to the caller.

```
ret
```

--- 

### retval `0xB2`
Engine Repr: *CT_INSTR_RETURN_VAL*

Return from a procedure while also returning a value to the caller.

```
retval $x
```

Returns whatever is present in $x. 

> Returning from procedure 0 (if it is the first procedure called and is not recursively called again) has the same effect as `CT_INSTR_HALT`

---

### modcall `0xBA`
Engine Repr: *CT_INSTR_MODCALL*

Call a registered module function.
```
modcall $x $y $z
```
`$x` contains the module function ID, `$y` is the starting slot for its arguments, and `$z` is the slot where its return value is written.

The module function ID is packed such that the upper 32 bits hold the module ID and the bottom 32 bits hold the function ID.

---

### bocreate `0xC0`
Engine Repr: *CT_INSTR_BO_CREATE*

Allocate a bytes object with capacity `$y` bytes and store it in `$x`.
```
bocreate $x $y
```

---

### bogetbyte `0xC1`
Engine Repr: *CT_INSTR_BO_GET_BYTE*

Read the byte at index `$z` from bytes object `$y` into `$x`.
```
bogetbyte $x $y $z
```
The index must be less than the object's current length.

---

### bosetbyte `0xC2`
Engine Repr: *CT_INSTR_BO_SET_BYTE*

Write the low byte of `$z` at index `$y` in bytes object `$x`.
```
bosetbyte $x $y $z
```
The index must be less than the object's current length.

---

### bogetcap `0xC3`
Engine Repr: *CT_INSTR_BO_GET_CAP*

Write bytes object `$y`'s capacity in bytes to `$x`.
```
bogetcap $x $y
```

---

### bogetlen `0xC4`
Engine Repr: *CT_INSTR_BO_GET_LEN*

Write bytes object `$y`'s current length in bytes to `$x`.
```
bogetlen $x $y
```

---

### bosetlen `0xC5`
Engine Repr: *CT_INSTR_BO_SET_LEN*

Set bytes object `$x`'s current length to the value in `$y`. The requested length must not exceed the object's capacity.
```
bosetlen $x $y
```

---

### boload `0xC6`
Engine Repr: *CT_INSTR_BO_LOAD*

Copy bytes from the image data section into a bytes object.
```
boload $x $y $z
```
`$x` is the destination bytes object, `$y` is the destination byte offset, and `$z` packs the data-section offset in its upper 32 bits and the byte count in its lower 32 bits.

---

### socreate `0xCA`
Engine Repr: *CT_INSTR_SO_CREATE*

Allocate a slot object with `$y` slots and store it in `$x`.
```
socreate $x $y
```

---

### socount `0xCB`
Engine Repr: *CT_INSTR_SO_COUNT*

Write the number of slots in slot object `$y` to `$x`.
```
socount $x $y
```

---

### soget `0xCC`
Engine Repr: *CT_INSTR_SO_GET*

Read slot `$z` from slot object `$y` into `$x`.
```
soget $x $y $z
```

---

### soset `0xCD`
Engine Repr: *CT_INSTR_SO_SET*

Write the value in `$z` to slot `$y` of slot object `$x`.
```
soset $x $y $z
```

---

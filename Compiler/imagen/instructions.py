
from enum import Enum
from Compiler.imagen.definitions import Format


class InstrSet(Enum):
	"""
	Instruction Set!
	Instruction values store (opcode, [format1, format2, ...])
	where opcode is the opcode duh
	and the second element is a list with the number of arguments with their formats
	"""

	null     = (0x00, [])
	halt     = (0x01, [Format.u8])
	out      = (0x02, [Format.u8, Format.u8])

	mov      = (0x20, [Format.u8, Format.u8])
	loadi16  = (0x21, [Format.u8, Format.i16])
	loadi32  = (0x22, [Format.u8, Format.i32])
	loadu32  = (0x23, [Format.u8, Format.u32])
	loadf32  = (0x24, [Format.u8, Format.f32])
	loadbyte = (0x25, [Format.u8, Format.u8])
	loadi64  = (0x26, [Format.u8, Format.u64])
	loadu64  = (0x27, [Format.u8, Format.u64])
	loadf64  = (0x28, [Format.u8, Format.u64])
	i2f      = (0x2A, [Format.u8, Format.u8])
	f2i      = (0x2B, [Format.u8, Format.u8])
	u2f      = (0x2C, [Format.u8, Format.u8])
	f2u      = (0x2D, [Format.u8, Format.u8])

	addi     = (0x30, [Format.u8, Format.u8, Format.u8])
	subi     = (0x31, [Format.u8, Format.u8, Format.u8])
	muli     = (0x32, [Format.u8, Format.u8, Format.u8])
	divi     = (0x33, [Format.u8, Format.u8, Format.u8])
	modi     = (0x34, [Format.u8, Format.u8, Format.u8])
	negi     = (0x35, [Format.u8, Format.u8])
	absi     = (0x36, [Format.u8, Format.u8])
	divu     = (0x37, [Format.u8, Format.u8, Format.u8])
	modu     = (0x38, [Format.u8, Format.u8, Format.u8])
	inc      = (0x3A, [Format.u8])
	dec      = (0x3B, [Format.u8])

	addf     = (0x50, [Format.u8, Format.u8, Format.u8])
	subf     = (0x51, [Format.u8, Format.u8, Format.u8])
	mulf     = (0x52, [Format.u8, Format.u8, Format.u8])
	divf     = (0x53, [Format.u8, Format.u8, Format.u8])
	negf     = (0x54, [Format.u8, Format.u8])
	absf     = (0x55, [Format.u8, Format.u8])

	and_     = (0x60, [Format.u8, Format.u8, Format.u8])
	or_      = (0x61, [Format.u8, Format.u8, Format.u8])
	not_     = (0x62, [Format.u8, Format.u8])
	xor      = (0x63, [Format.u8, Format.u8, Format.u8])
	band     = (0x70, [Format.u8, Format.u8, Format.u8])
	bor      = (0x71, [Format.u8, Format.u8, Format.u8])
	bnot     = (0x73, [Format.u8, Format.u8])
	bxor     = (0x74, [Format.u8, Format.u8, Format.u8])
	bshl     = (0x75, [Format.u8, Format.u8, Format.u8])
	bshr     = (0x76, [Format.u8, Format.u8, Format.u8])
	bshra    = (0x77, [Format.u8, Format.u8, Format.u8])

	cmpi     = (0x80, [Format.u8, Format.u8])
	cmpu     = (0x81, [Format.u8, Format.u8])
	cmpf     = (0x82, [Format.u8, Format.u8])
	eq       = (0x90, [Format.u8])
	ne       = (0x91, [Format.u8])
	lt       = (0x92, [Format.u8])
	le       = (0x93, [Format.u8])
	gt       = (0x94, [Format.u8])
	ge       = (0x95, [Format.u8])

	jmp      = (0xA0, [Format.i32])
	jmpeq    = (0xA1, [Format.i32])
	jmpne    = (0xA2, [Format.i32])
	jmpgt    = (0xA3, [Format.i32])
	jmpge    = (0xA4, [Format.i32])
	jmplt    = (0xA5, [Format.i32])
	jmple    = (0xA6, [Format.i32])
	jmpif    = (0xA7, [Format.u8, Format.i32])
	jmpifn   = (0xA8, [Format.u8, Format.i32])

	call     = (0xB0, [Format.u8, Format.u8, Format.u8])
	ret      = (0xB1, [])
	retval   = (0xB2, [Format.u8])
	modcall  = (0xBA, [Format.u8, Format.u8, Format.u8])

	bocreate   = (0xC0, [Format.u8, Format.u8])
	bogetbyte  = (0xC1, [Format.u8, Format.u8, Format.u8])
	bosetbyte  = (0xC2, [Format.u8, Format.u8, Format.u8])
	bogetcap   = (0xC3, [Format.u8, Format.u8])
	bogetlen   = (0xC4, [Format.u8, Format.u8])
	bosetlen   = (0xC5, [Format.u8, Format.u8])
	boload     = (0xC6, [Format.u8, Format.u8, Format.u8])

	socreate   = (0xCA, [Format.u8, Format.u8])
	socount    = (0xCB, [Format.u8, Format.u8])
	soget      = (0xCC, [Format.u8, Format.u8, Format.u8])
	soset      = (0xCD, [Format.u8, Format.u8, Format.u8])

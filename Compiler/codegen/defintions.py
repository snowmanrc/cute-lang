from Compiler.error import CodeGenError
from typing import Literal

from Compiler.imagen.instructions import InstrSet
from Compiler.parsing.op import BinaryOpType


# operation to instruction mapping
# singular when an operator has no variants
# list of instruction when the operator might have variants.
# for list of possible variants, the format is [int, uint, float]
INSTRUCTION_ENCODING_TABLE: dict[BinaryOpType, list[InstrSet] | InstrSet] = {
	BinaryOpType.Add: [InstrSet.addi, InstrSet.addi, InstrSet.addf],
	BinaryOpType.Sub: [InstrSet.subi, InstrSet.subi, InstrSet.subf],
	BinaryOpType.Mul: [InstrSet.muli, InstrSet.muli, InstrSet.mulf],
	BinaryOpType.Div: [InstrSet.divi, InstrSet.divu, InstrSet.divf],
	BinaryOpType.Mod: [InstrSet.modi, InstrSet.modu, InstrSet.modu], # No modf exists. # todo
	BinaryOpType.And: InstrSet.and_,
	BinaryOpType.Or: InstrSet.or_,
	BinaryOpType.BitAnd: InstrSet.band,
	BinaryOpType.BitOr: InstrSet.bor,
	BinaryOpType.BitXor: InstrSet.bxor,
	BinaryOpType.Shl: InstrSet.bshl,
	BinaryOpType.Shr: InstrSet.bshr
}


def map_typed_instruction(variants: list[InstrSet], t: Literal["int", "uint", "float"]) -> InstrSet:
	match t:
		case "int":
			return variants[0]
		case "uint":
			return variants[1]
		case "float":
			return variants[2]
		case _:
			raise CodeGenError("Unknown operation type")


# comparison operation to instruction mapping
# the reason this is seperate from the above mapping is because comparison operations can have different follow up instructions
# depending upon the context
CMP_INSTRUCTION_ENCODING_TABLE: dict[BinaryOpType, InstrSet] = {
	BinaryOpType.Eq: InstrSet.eq,
	BinaryOpType.Neq: InstrSet.ne,
	BinaryOpType.Lt: InstrSet.lt,
	BinaryOpType.Lte: InstrSet.le,
	BinaryOpType.Gt: InstrSet.gt,
	BinaryOpType.Gte: InstrSet.ge,
}
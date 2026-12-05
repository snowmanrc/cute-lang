from Compiler.imagen.instructions import InstrSet
from Compiler.parsing.op import BinaryOpType

# operation to instruction mapping
INSTRUCTION_ENCODING_TABLE: dict[BinaryOpType, InstrSet] = {
	BinaryOpType.Add: InstrSet.addi,
	BinaryOpType.Sub: InstrSet.subi,
	BinaryOpType.Mul: InstrSet.muli,
	BinaryOpType.Div: InstrSet.divi,
	BinaryOpType.Mod: InstrSet.modi,
	BinaryOpType.And: InstrSet.and_,
	BinaryOpType.Or: InstrSet.or_,
	BinaryOpType.BitAnd: InstrSet.band,
	BinaryOpType.BitOr: InstrSet.bor,
	BinaryOpType.BitXor: InstrSet.bxor,
	BinaryOpType.Shl: InstrSet.bshl,
	BinaryOpType.Shr: InstrSet.bshr
}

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

from Compiler.error import CodeGenError
from dataclasses import dataclass
from abc import ABC, abstractmethod

from Compiler.imagen.instructions import InstrSet
from Compiler.imagen.image import ImageBuilder, Format


@dataclass
class CompileableUnit(ABC):
	"A unit that can be compiled."

	def __init__(self) -> None:
		pass

	@abstractmethod
	def assemble(self, builder: ImageBuilder):
		pass


@dataclass
class ReferenceUnit(ABC):
	"A unit that can be a reference of another unit."

	def __init__(self) -> None:
		pass

	@abstractmethod
	def refer(self, builder: ImageBuilder) -> Format:
		pass


# Codegen Units

@dataclass
class Instruction(CompileableUnit):
	"Represents a single instruction."

	details: InstrSet
	arguments: list[int | float | "ReferenceUnit"]


	def __post_init__(self) -> None:
		expected_argument_count = len(self.details.value[1])
		if len(self.arguments) != expected_argument_count:
			raise CodeGenError(
				f"Instruction {self.details.name} requires {expected_argument_count} arguments; "
				f"got {len(self.arguments)}."
			)


	def __repr__(self) -> str:
		arguments = " ".join(
			repr(argument) for argument in self.arguments
		)
		return f"{self.details.name} {arguments}".rstrip()


	def assemble(self, builder: ImageBuilder):
		instruction, arg_fmts = self.details.value
		builder.add_to_instr_pool(Format.u8, instruction)

		for i in range(len(arg_fmts)):
			arg = self.arguments[i]

			if isinstance(arg, ReferenceUnit):
				fmt = arg.refer(builder)

				if fmt != arg_fmts[i]:
					raise CodeGenError(f"Incompatible reference unit. Cannot write {fmt} in place of {arg_fmts[i]}")
				continue

			builder.add_to_instr_pool(arg_fmts[i], arg)


@dataclass
class Label(CompileableUnit, ReferenceUnit):
	"A label. Labels with the same id are considered the same label."

	id: int

	def __repr__(self) -> str:
		return f"L{self.id}:"


	def assemble(self, builder: ImageBuilder):
		builder.mark_label(self.id)


	def refer(self, builder: ImageBuilder) -> Format:
		builder.refer_label(self.id)
		builder.add_to_instr_pool(Format.i32, 0)
		return Format.i32


@dataclass
class Constant(CompileableUnit, ReferenceUnit):
	"A constant to be added to the data blob."

	value: int | float | bytes
	length: int
	fmt: Format | str


	def __repr__(self) -> str:
		return f"Constant {self.fmt} {self.value!r}"


	def assemble(self, builder: ImageBuilder):
		self._offset = builder.add_to_data_blob(self.fmt, self.value)


	def refer(self, builder: ImageBuilder) -> Format:

		if not hasattr(self, "_offset"):
			raise CodeGenError(f"{self} not registered yet. Does not have offset!")


		if not (0 <= self._offset <= 0xFFFFFFFF):
			raise CodeGenError(f"{self} offset {self._offset} does not fit in 32 bits")
		if not (0 <= self.length <= 0xFFFFFFFF):
			raise CodeGenError(f"{self} length {self.length} does not fit in 32 bits")

		packed = (self._offset << 32) | self.length
		builder.add_to_instr_pool(Format.u64, packed)
		return Format.u64
	

@dataclass
class Procedure(CompileableUnit):
	"A procedure defintion."
	id: int
	argument_count: int
	instructions: list[Instruction | Label]


	def __repr__(self) -> str:
		instructions = "\n".join(repr(instruction) for instruction in self.instructions)
		header = f"-- Procedure {self.id} {self.argument_count}"
		return f"{header}\n\n{instructions}"


	def assemble(self, builder: ImageBuilder):
		builder.new_proc(self.id, self.argument_count)
		for instr in self.instructions:
			instr.assemble(builder)
		builder.end_procedure()


@dataclass
class Program(CompileableUnit):
	"A complete cute program."
	constants: list[Constant]
	procedures: list[Procedure]


	def __repr__(self) -> str:
		header = "- Program\n"
		units = [*self.constants, *self.procedures]
		return header + "\n".join(repr(unit) for unit in units)


	def assemble(self, builder: ImageBuilder):

		for const in self.constants:
			const.assemble(builder)

		for proc in self.procedures:
			proc.assemble(builder)

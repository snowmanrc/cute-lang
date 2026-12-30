from Compiler.error import CodeGenError
from Compiler.codegen.defintions import CMP_INSTRUCTION_ENCODING_TABLE, INSTRUCTION_ENCODING_TABLE, map_typed_instruction
from Compiler.codegen.state import GeneratorState
from Compiler.parsing.op import BinaryOpType, UnaryOpType
from Compiler.parsing.nodes import Node, NodeVisitor
from Compiler.imagen.image import ImageBuilder
from Compiler.codegen.units import Program, Procedure, Label, Constant, Instruction, InstrSet, ReferenceUnit
from Compiler.codegen.builtin import BuiltinHandler

from Compiler.checking.conversions import CastKind

import Compiler.resolution.symbols as syms


class CodeGenerator(NodeVisitor):
	"""
	Converts the fully resolved and checked program into a bytecode.
	"""

	def __init__(self) -> None:
		super().__init__()
		self._state = GeneratorState()
		self._image_builder = ImageBuilder()
		self._program = Program([], [])
		self._builtin_handler = BuiltinHandler(self._state, self._image_builder, self._program)

		self._entrypoint_found = False


	def generate(self, program: Node.Program, outpath: str):

		self._visitProgram(program)

		if not self._entrypoint_found:
			raise CodeGenError("main not defined in root scope.")

		self._program.assemble(self._image_builder)
		image = self._image_builder.generate()

		with open(outpath, "wb") as file:
			file.write(image)


	def _assignProcedureId(self, func: syms.Function):
		if func.is_entrypoint:
			proc_id = 0
			self._entrypoint_found = True
		else:
			proc_id = self._state.generateProcedureId()

		self._state.assignProcId(id(func), proc_id)


	def _visitProgram(self, node: Node.Program):

		for source in node.sources.values():
			self._visit(source)

		return node


	def _visitSource(self, node: Node.Source):
		for artifact in node.artifacts:
			self._visit(artifact)
		return node



	def _visitCompilerDirective(self, node: Node.CompilerDirective):
		return node


	def _visitNamespace(self, node: Node.Namespace):
		for artifact in node.artifacts:
			self._visit(artifact)
		return node


	def _visitFunction(self, node: Node.Function):

		assert node.symbol

		try:
			proc_id = self._state.getAssignedProcId(id(node.symbol))
		except KeyError:
			self._assignProcedureId(node.symbol)
			proc_id = self._state.getAssignedProcId(id(node.symbol))

		proc = Procedure(proc_id, len(node.params), [])

		self._state.newProcedure(proc)

		for param in node.params:
			self._visit(param)

		self._visit(node.body)

		self._program.procedures.append(proc)

		self._state.endProcedure()

		return node


	def _visitStruct(self, node: Node.Struct):
		return super()._visitStruct(node)


	def _visitBlock(self, node: Node.Block):
		expr_slot: int | None = None

		for stmt in node.statements:
			self._visit(stmt)
			expr_slot = self._state.popSlot()
		assert expr_slot is not None
		self._state.pushSlot(expr_slot)
		return node


	def _visitIf(self, node: Node.If):

		back_slot = self._state.getTempSlot()
		assert back_slot is not None

		end_if_label = Label(self._state.label())
		else_branch_label = Label(self._state.label())

		self._visit(node.condition)
		condition_slot = self._state.popSlot()
		self._state.freeSlotIfTemp(condition_slot)

		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.jmpifn, [condition_slot, else_branch_label if node.else_branch else end_if_label])
		)
		self._visit(node.then_branch)
		then_expr_slot = self._state.popSlot()
		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.mov, [back_slot, then_expr_slot])
		)

		if node.else_branch:
			self._state.getCurrentProcedure().instructions.append(Instruction(InstrSet.jmp, [end_if_label]))
			self._state.getCurrentProcedure().instructions.append(else_branch_label)
			self._visit(node.else_branch)

			else_slot = self._state.popSlot() # works both for else and else if

			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.mov, [back_slot, else_slot])
			)			


		self._state.pushSlot(back_slot)

		self._state.getCurrentProcedure().instructions.append(end_if_label)

		return node


	def _visitWhile(self, node: Node.While):

		loop_start = Label(self._state.label())
		loop_end = Label(self._state.label())
		self._state.getCurrentProcedure().instructions.append(loop_start)

		self._visit(node.condition)
		t1 = self._state.popSlot()
		self._state.freeSlotIfTemp(t1)
		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.jmpifn, [t1, loop_end])
		)
		self._visit(node.body) 
		# node.body has already pushed the necessary slot to the stack
		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.jmp, [loop_start])
		)
		self._state.getCurrentProcedure().instructions.append(loop_end)

		return node


	def _visitFor(self, node: Node.For):

		loop_start = Label(self._state.label())
		loop_end = Label(self._state.label())
		self._visit(node.init)
		self._state.getCurrentProcedure().instructions.append(loop_start)
		self._visit(node.condition)
		t1 = self._state.popSlot()
		self._state.freeSlotIfTemp(t1)
		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.jmpifn, [t1, loop_end])
		)
		self._visit(node.body)
		body_slot = self._state.popSlot()
		self._visit(node.step)
		self._state.pushSlot(body_slot)
		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.jmp, [loop_start])
		)
		self._state.getCurrentProcedure().instructions.append(loop_end)

		return node


	def _visitDeclaration(self, node: Node.Declaration):

		slot = self._state.getSlot()
		assert slot is not None

		self._state.assignSlot(id(node.refers), slot)

		if node.value is not None:
			self._visit(node.value)

			value_slot = self._state.popSlot()

			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.mov, [slot, value_slot])
			)
			self._state.freeSlotIfTemp(value_slot)

		self._state.pushSlot(slot)

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):
		self._builtin_handler.handle(node)
		self._state.pushSlot(0) # this is fine, but should be in builtin handler
		return node


	def _visitLiteral(self, node: Node.Literal):
		slot = self._state.getTempSlot()

		value: int | float | ReferenceUnit = 0

		if slot is None:
			raise CodeGenError()

		match node.type:
			case "int":
				instr = InstrSet.loadi32
				value = int(node.value)
			case "float":
				instr = InstrSet.loadf32
				value = float(node.value)
			case "bool":
				instr = InstrSet.loadbyte
				value = 1 if node.value else 0
			case "char":
				instr = InstrSet.loadbyte
				value = ord(str(node.value))
			case "string":
				data = str(node.value).encode()
				const = Constant(data, len(data), f"{len(data)}s")
				self._program.constants.append(const)
				instr = InstrSet.loadu64
				value = const

		self._state.getCurrentProcedure().instructions.append(Instruction(instr, [slot, value]))
		self._state.pushSlot(slot)

		return node


	def _visitIdentifier(self, node: Node.Identifier):

		referred_sym = node.refers
		assert referred_sym is not None

		# todo: bad approach
		# identifier should not here maybe?

		if isinstance(referred_sym, syms.Variable):
			self._state.pushSlot(self._state.getAssignedSlot(id(referred_sym)))

		elif isinstance(referred_sym, syms.Function):
			try:
				proc_id = self._state.getAssignedProcId(id(referred_sym))
			except KeyError:
				self._assignProcedureId(referred_sym)
				proc_id = self._state.getAssignedProcId(id(referred_sym))

			slot = self._state.getTempSlot()

			assert slot is not None

			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.loadu32, [slot, proc_id])
			)

			self._state.pushSlot(slot)

		else:
			raise CodeGenError(f"Identifier {node.value} refers to {node.refers} which cannot be converted into any bytecode representative.")

		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):

		self._visit(node.left)
		self._visit(node.right)

		# todo:  also needs to be perfected

		t2 = self._state.popSlot()
		t1 = self._state.popSlot()

		if node.op == BinaryOpType.Assign:
			mov = Instruction(InstrSet.mov, [t1, t2])
			self._state.pushSlot(t1)
			self._state.getCurrentProcedure().instructions.append(mov)

		elif node.op in INSTRUCTION_ENCODING_TABLE:
			slot = self._state.getTempSlot()
			assert slot is not None
			instrs = INSTRUCTION_ENCODING_TABLE[node.op]

			if isinstance(instrs, InstrSet):
				operation = Instruction(instrs, [slot, t1, t2])
			else:
				assert node.op_type
				instr = map_typed_instruction(instrs, node.op_type)
				operation = Instruction(instr, [slot, t1, t2])

			self._state.getCurrentProcedure().instructions.append(operation)
			self._state.pushSlot(slot)

		elif node.op in CMP_INSTRUCTION_ENCODING_TABLE:
			slot = self._state.getTempSlot()
			assert slot is not None
			instr = CMP_INSTRUCTION_ENCODING_TABLE[node.op]
			self._state.getCurrentProcedure().instructions.append(Instruction(InstrSet.cmpi, [t1, t2]))
			self._state.getCurrentProcedure().instructions.append(Instruction(instr, [slot]))
			self._state.pushSlot(slot)

		self._state.freeSlotIfTemp(t2)
		self._state.freeSlotIfTemp(t1)

		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		self._visit(node.operand)
		t1 = self._state.popSlot()

		slot = self._state.getTempSlot()
		assert slot is not None
		
		if node.op == UnaryOpType.Not:
			self._state.getCurrentProcedure().instructions.append(Instruction(InstrSet.not_, [slot, t1]))
		elif node.op == UnaryOpType.BitNot:
			self._state.getCurrentProcedure().instructions.append(Instruction(InstrSet.bnot, [slot, t1]))
		elif node.op == UnaryOpType.Negate:
			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.negi if node.op_type == "int" else InstrSet.negf, [slot, t1])
			)

		self._state.pushSlot(slot)
		
		return node


	def _visitCall(self, node: Node.Call):

		slots = self._state.getContinousTempSlots(len(node.args))

		if len(node.args) > 0:
			assert slots is not None

			for i, arg in enumerate(node.args):
				self._visit(arg)
				expr_slot = self._state.popSlot()
				mov = Instruction(InstrSet.mov, [slots[i], expr_slot])
				self._state.getCurrentProcedure().instructions.append(mov)
				self._state.freeSlotIfTemp(expr_slot)

		self._visit(node.callee)

		callee_slot = self._state.popSlot()
		return_slot = self._state.getTempSlot()

		assert return_slot is not None
		arg_start_slot = slots[0] if slots is not None else 0

		self._state.getCurrentProcedure().instructions.append(
			Instruction(InstrSet.call, [callee_slot, arg_start_slot, return_slot])
		)

		self._state.pushSlot(return_slot)
		self._state.freeSlotIfTemp(callee_slot)

		if slots is not None:
			for slot in slots:
				self._state.freeSlotIfTemp(slot)

		return node


	def _visitReturn(self, node: Node.Return):
		if node.value is not None:
			self._visit(node.value)
			slot = self._state.popSlot()
			self._state.freeSlotIfTemp(slot)
			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.retval, [slot])
			)
		else:
			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.ret, [])
			)

		self._state.pushSlot(0) # this is fine
		return node


	def _visitTypeCast(self, node: Node.TypeCast):

		self._visit(node.value)
		src_slot = self._state.popSlot()

		assert node.kind is not None

		match node.kind:
			case CastKind.NoOp | CastKind.BitCast | CastKind.I2U | CastKind.U2I:
				self._state.pushSlot(src_slot)
				return node
			case CastKind.I2F:
				instr = InstrSet.i2f
			case CastKind.F2I:
				instr = InstrSet.f2i
			case CastKind.U2F:
				instr = InstrSet.u2f
			case CastKind.F2U:
				instr = InstrSet.f2u
			case _:
				raise CodeGenError("unsupported cast kind")

		slot = self._state.getTempSlot()
		assert slot is not None

		self._state.getCurrentProcedure().instructions.append(
			Instruction(instr, [slot, src_slot])
		)

		self._state.pushSlot(slot)
		return node


	def _visitNamespaceAccess(self, node: Node.NamespaceAccess):
		referred_sym = node.refers
		assert referred_sym is not None

		# todo: bad approach
		# identifier should not here maybe?

		if isinstance(referred_sym, syms.Variable):
			self._state.pushSlot(self._state.getAssignedSlot(id(referred_sym)))

		elif isinstance(referred_sym, syms.Function):
			try:
				proc_id = self._state.getAssignedProcId(id(referred_sym))
			except KeyError:
				self._assignProcedureId(referred_sym)
				proc_id = self._state.getAssignedProcId(id(referred_sym))

			slot = self._state.getTempSlot()

			assert slot is not None

			self._state.getCurrentProcedure().instructions.append(
				Instruction(InstrSet.loadu32, [slot, proc_id])
			)

			self._state.pushSlot(slot)

		else:
			raise CodeGenError(f"Identifier {node} refers to {node.refers} which cannot be converted into any bytecode representative.")

		return node


	def _visitMemberAccess(self, node: Node.MemberAccess):
		return node


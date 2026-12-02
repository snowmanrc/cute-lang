from Compiler.codegen.state import GeneratorState
from Compiler.parsing.op import BinaryOpType, UnaryOpType
from Compiler.parsing.nodes import Node, NodeVisitor
from Compiler.codegen.image import ImageBuilder
from Compiler.codegen.program import Program, Procedure, Label, Constant, Instruction, InstrSet
from Compiler.codegen.builtin import BuiltinHandler

import Compiler.resolution.symbols as syms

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

CMP_INSTRUCTION_ENCODING_TABLE: dict[BinaryOpType, InstrSet] = {
	BinaryOpType.Eq: InstrSet.eq,
	BinaryOpType.Neq: InstrSet.ne,
	BinaryOpType.Lt: InstrSet.lt,
	BinaryOpType.Lte: InstrSet.le,
	BinaryOpType.Gt: InstrSet.gt,
	BinaryOpType.Gte: InstrSet.ge,
}


class CodeGenerator(NodeVisitor):


	def __init__(self) -> None:
		super().__init__()
		self.state = GeneratorState()
		self.builder = ImageBuilder()
		self.program = Program([], [])
		self.builtin = BuiltinHandler(self.state, self.builder, self.program)

		self.entrypoint_found = False


	def generate(self, program: Node.Program, outpath: str):

		self._visitProgram(program)

		if not self.entrypoint_found:
			raise ValueError("main not defined in root scope.")

		# generator state and other stuff needs to be reset here too # todo

		self.program.assemble(self.builder)
		image = self.builder.compile()

		with open(outpath, "wb") as file:
			file.write(image)


	def _assignProcedureId(self, func: syms.Function):
		if func.is_entrypoint:
			proc_id = 0
			self.entrypoint_found = True
		else:
			proc_id = self.state.get_procedure_id()

		self.state.assign_proc_id(id(func), proc_id)


	def _visitProgram(self, node: Node.Program):

		for artif in node.artifacts:
			self._visit(artif)

		return node


	def _visitFunction(self, node: Node.Function):

		assert node.symbol
		try:
			proc_id = self.state.get_assigned_proc_id(id(node.symbol))
		except KeyError:
			self._assignProcedureId(node.symbol)
			proc_id = self.state.get_assigned_proc_id(id(node.symbol))

		proc = Procedure(proc_id, len(node.params), [])

		self.state.new_procedure(proc)

		for param in node.params:
			self._visit(param)

		self._visit(node.body)

		self.program.procedures.append(proc)

		self.state.end_procedure()

		return node


	def _visitLiteral(self, node: Node.Literal):
		slot = self.state.get_tmp_slot()

		value: int | float

		if slot is None:
			raise ValueError()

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
				raise ValueError("String literals are not supported yet.")

		self.state.current_procedure().instructions.append(
			Instruction(instr, [slot, value])
		)

		self.state.push_slot(slot)
		return node


	def _visitIdentifier(self, node: Node.Identifier):

		referred_sym = node.refers
		assert referred_sym is not None

		if isinstance(referred_sym, syms.Variable):
			self.state.push_slot(self.state.get_assigned_slot(id(referred_sym)))

		elif isinstance(referred_sym, syms.Function):
			try:
				proc_id = self.state.get_assigned_proc_id(id(referred_sym))
			except KeyError:
				self._assignProcedureId(referred_sym)
				proc_id = self.state.get_assigned_proc_id(id(referred_sym))

			slot = self.state.get_tmp_slot()

			assert slot is not None

			self.state.current_procedure().instructions.append(
				Instruction(InstrSet.loadu32, [slot, proc_id])
			)

			self.state.push_slot(slot)

		else:
			raise RuntimeWarning(f"Identifier {node.value} refers to {node.refers} which cannot be converted into any bytecode representative.")

		return node


	def _visitBlock(self, node: Node.Block):
		for stmt in node.statements:
			self._visit(stmt)
		return node


	def _visitIf(self, node: Node.If):

		end_if_label = Label(self.state.label())
		else_branch_label = Label(self.state.label())

		self._visit(node.condition)
		condition_slot = self.state.pop_slot()
		self.state.free_slot_if_tmp(condition_slot)

		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.jmpifn, [condition_slot, else_branch_label if node.else_branch else end_if_label])
		)
		self._visit(node.then_branch)

		if node.else_branch:
			self.state.current_procedure().instructions.append(Instruction(InstrSet.jmp, [end_if_label]))
			self.state.current_procedure().instructions.append(else_branch_label)
			self._visit(node.else_branch)

		self.state.current_procedure().instructions.append(end_if_label)

		return node


	def _visitWhile(self, node: Node.While):

		loop_start = Label(self.state.label())
		loop_end = Label(self.state.label())
		self.state.current_procedure().instructions.append(loop_start)

		self._visit(node.condition)
		t1 = self.state.pop_slot()
		self.state.free_slot_if_tmp(t1)
		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.jmpifn, [t1, loop_end])
		)
		self._visit(node.body)
		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.jmp, [loop_start])
		)
		self.state.current_procedure().instructions.append(loop_end)

		return node


	def _visitFor(self, node: Node.For):

		loop_start = Label(self.state.label())
		loop_end = Label(self.state.label())
		self._visit(node.init)
		self.state.current_procedure().instructions.append(loop_start)
		self._visit(node.condition)
		t1 = self.state.pop_slot()
		self.state.free_slot_if_tmp(t1)
		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.jmpifn, [t1, loop_end])
		)
		self._visit(node.body)
		self._visit(node.step)
		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.jmp, [loop_start])
		)
		self.state.current_procedure().instructions.append(loop_end)

		return node


	def _visitDeclaration(self, node: Node.Declaration):

		slot = self.state.get_slot()
		assert slot is not None

		self.state.assign_slot(id(node.symbol), slot)

		if node.value is not None:
			self._visit(node.value)

			value_slot = self.state.pop_slot()

			self.state.current_procedure().instructions.append(
				Instruction(InstrSet.mov, [slot, value_slot])
			)
			self.state.free_slot_if_tmp(value_slot)

		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):
		self._visit(node.left)
		self._visit(node.right)

		t2 = self.state.pop_slot()
		t1 = self.state.pop_slot()

		if node.op == BinaryOpType.Assign:
			mov = Instruction(InstrSet.mov, [t1, t2])
			self.state.current_procedure().instructions.append(mov)

		elif node.op in INSTRUCTION_ENCODING_TABLE:
			slot = self.state.get_tmp_slot()
			assert slot is not None
			instr = INSTRUCTION_ENCODING_TABLE[node.op]
			operation = Instruction(instr, [slot, t1, t2])
			self.state.current_procedure().instructions.append(operation)
			self.state.push_slot(slot)

		elif node.op in CMP_INSTRUCTION_ENCODING_TABLE:
			slot = self.state.get_tmp_slot()
			assert slot is not None
			instr = CMP_INSTRUCTION_ENCODING_TABLE[node.op]
			self.state.current_procedure().instructions.append(Instruction(InstrSet.cmpi, [t1, t2]))
			self.state.current_procedure().instructions.append(Instruction(instr, [slot]))
			self.state.push_slot(slot)

		self.state.free_slot_if_tmp(t2)
		self.state.free_slot_if_tmp(t1)

		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		return node


	def _visitReturn(self, node: Node.Return):
		if node.value is not None:
			self._visit(node.value)
			slot = self.state.pop_slot()
			self.state.free_slot_if_tmp(slot)
			self.state.current_procedure().instructions.append(
				Instruction(InstrSet.retval, [slot])
			)
		else:
			self.state.current_procedure().instructions.append(
				Instruction(InstrSet.ret, [])
			)

		return node


	def _visitCall(self, node: Node.Call):

		slots = self.state.get_continous_tmp_slots(len(node.args))

		if len(node.args) > 0:

			assert slots is not None

			for i, arg in enumerate(node.args):
				self._visit(arg)
				expr_slot = self.state.pop_slot()
				mov = Instruction(InstrSet.mov, [slots[i], expr_slot])
				self.state.current_procedure().instructions.append(mov)
				self.state.free_slot_if_tmp(expr_slot)

		self._visit(node.callee)

		callee_slot = self.state.pop_slot()
		return_slot = self.state.get_tmp_slot()

		assert return_slot is not None
		arg_start_slot = slots[0] if slots is not None else 0

		self.state.current_procedure().instructions.append(
			Instruction(InstrSet.call, [callee_slot, arg_start_slot, return_slot])
		)

		self.state.push_slot(return_slot)
		self.state.free_slot_if_tmp(callee_slot)

		if slots is not None:
			for slot in slots:
				self.state.free_slot_if_tmp(slot)

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):
		self.builtin.handle(node)
		return node


	def _visitContainer(self, node: Node.Container):
		return super()._visitContainer(node)


	def _visitContainerImpl(self, node: Node.ContainerImpl):
		return super()._visitContainerImpl(node)

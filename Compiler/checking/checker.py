from typing import Optional

import Compiler.resolution.var as var
import Compiler.resolution.symbols as sym

from Compiler.parsing.nodes import Node, NodeType, NodeVisitor
from Compiler.parsing.op import BinaryOpType, UnaryOpType

from Compiler.checking.conversions import CastKind, classify_conversion
from Compiler.error import CheckingError


# todoo: instead of the type of an expression also being represented by a "struct" have a dedicated "type" symbol instead

class TypeChecker(NodeVisitor):


	def __init__(self) -> None:
		super().__init__()
		self._current_symtable: sym.SymbolTable | None = None
		self._current_func_sym: Optional[sym.Function] = None

		self._first_pass = True


	def check(self, program: Node.Program):

		self._first_pass = True
		self._visitProgram(program)

		self._first_pass = False
		self._visitProgram(program)


	def _add_child_symtable(self, symtable: sym.SymbolTable):
		if self._current_symtable is not None:
			symtable.set_parent(self._current_symtable)
		self._current_symtable = symtable

	
	def _pop_child_symtable(self):
		if self._current_symtable is None:
			raise CheckingError("Current Symbol Table is None, cannot pop child off it. [unexpected]")
		self._current_symtable = self._current_symtable.parent


	def _get_symtable(self) -> sym.SymbolTable:
		if self._current_symtable is None:
			raise CheckingError("Current Symbol Table is None [unexpected]")
		return self._current_symtable


	def _visitProgram(self, node: Node.Program):
		
		self._add_child_symtable(node.symtable)

		for source in node.sources.values():
			self._visit(source)

		self._pop_child_symtable()

		return node


	def _visitSource(self, node: Node.Source):
		for index, artifact in enumerate(node.artifacts):
			node.artifacts[index] = self._visit(artifact)
		return node


	def _visitCompilerDirective(self, node: Node.CompilerDirective):
		return node


	def _visitNamespace(self, node: Node.Namespace):
		self._add_child_symtable(node.symtable)
		for index, artifact in enumerate(node.artifacts):
			node.artifacts[index] = self._visit(artifact)
		self._pop_child_symtable()
		return node


	def _visitFunction(self, node: Node.Function):

		self._add_child_symtable(node.symtable)

		assert node.symbol
		self.current_func_sym = node.symbol

		for index, decl in enumerate(node.params):
			node.params[index] = self._visit(decl)

		self._visit(node.return_type)

		if not isinstance(node.return_type.refers, sym.Struct):
			raise CheckingError("Function return must specify a struct.")
		
		node.symbol.returns = node.return_type.refers

		node.body = self._visit(node.body)

		self._pop_child_symtable()

		return node


	def _visitStruct(self, node: Node.Struct):

		assert node.symbol

		for index, member in enumerate(node.fields):
			node.fields[index] = self._visit(member)

		return node


	def _visitBlock(self, node: Node.Block):

		# NOTE IMPORTANT
		# NO blocks are visited in the first pass
		# This allows for all functions and structs to be properly typed and signatured!
		
		if self._first_pass:
			return node

		self._add_child_symtable(node.symtable)

		for index, stmt in enumerate(node.statements):
			node.statements[index] = self._visit(stmt)

		node.eptype = node.statements[-1].eptype

		self._pop_child_symtable()

		return node


	def _visitIf(self, node: Node.If):
		
		node.condition = self._visit(node.condition)

		if node.condition.eptype != var.BOOL_STRUCT:
			raise CheckingError("if condition must be bool.")

		node.then_branch = self._visit(node.then_branch)
		if node.else_branch:
			node.else_branch = self._visit(node.else_branch)

		# todoo: fix the type matching for the if branches

		node.eptype = node.then_branch.eptype


		return node


	def _visitWhile(self, node: Node.While):
		
		node.condition = self._visit(node.condition)

		if node.condition.eptype != var.BOOL_STRUCT:
			raise CheckingError("if condition must be bool.")

		node.body = self._visit(node.body)
		return node


	def _visitFor(self, node: Node.For):
		
		self._add_child_symtable(node.symtable)

		node.init = self._visit(node.init)
		node.condition = self._visit(node.condition)

		if node.condition.eptype != var.BOOL_STRUCT:
			raise CheckingError("if condition must be bool.")

		node.step = self._visit(node.step)
		node.body = self._visit(node.body)

		self._pop_child_symtable()

		return node


	def _visitDeclaration(self, node: Node.Declaration):

		assert node.refers
		assert isinstance(node.refers, sym.Variable)

		if node.type is not None:
			self._visit(node.type)
			type_sym = node.type.refers

			if not isinstance(type_sym, sym.Struct):
				raise CheckingError(f"Expected type to be a Struct, not {type_sym}.")
			
			node.eptype = type_sym

		if node.value is not None:
			self._visit(node.value)

			if node.type is None:
				node.eptype = node.value.eptype
			elif node.value.eptype != node.eptype:
				raise CheckingError(
					f"{node.value.eptype} is not assignable to {node.eptype} "
					f"in declaration of {node.name}."
				)

		if node.value is None and node.type is None:
			raise CheckingError(f"Declaration of {node.name} needs a type or an initializer.")

		node.refers.type = node.eptype

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):
		return node


	def _visitLiteral(self, node: Node.Literal):
		
		match node.type:
			case "int":    s =  var.INT_STRUCT
			case "float":  s =  var.FLOAT_STRUCT
			case "bool":   s =  var.BOOL_STRUCT
			case "char":   s =  var.CHAR_STRUCT
			case "string": s =  var.DBR_STRUCT

		node.eptype = s

		return node


	def _visitIdentifier(self, node: Node.Identifier):
		
		assert node.refers

		# if the identifier refers to a variable then that means
		# that the VALUE of the variable is what we are working with

		if isinstance(node.refers, sym.Variable):
			assert node.refers.type
			node.eptype = node.refers.type

		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):
		
		node.left = self._visit(node.left)
		node.right = self._visit(node.right)

		right_type = node.right.eptype
		left_type = node.left.eptype

		if right_type is None or left_type is None:
			raise CheckingError(f"Values cannot take part in a binary operation: {node.left} and {node.right}")

		if right_type != left_type:
			raise CheckingError(f"Cannot perform {node.op} between {node.left} and {node.right}.")

		if node.op == BinaryOpType.Assign:
			if not isinstance(node.left.refers, sym.Variable):
				raise CheckingError("The left side of an assignment must be a variable.")
			node.eptype = right_type

		elif node.op == BinaryOpType.Access:
			node.eptype = var.BOOL_STRUCT

		elif node.op in (
			BinaryOpType.Eq,
			BinaryOpType.Neq,
			BinaryOpType.Lt,
			BinaryOpType.Lte,
			BinaryOpType.Gt,
			BinaryOpType.Gte,
		):
			node.eptype = var.BOOL_STRUCT

		elif node.op in (BinaryOpType.And, BinaryOpType.Or):
			if left_type != var.BOOL_STRUCT or right_type != var.BOOL_STRUCT:
				raise CheckingError(f"{node.op} requires bool operands.")
			node.eptype = var.BOOL_STRUCT

		else:
			if left_type == var.INT_STRUCT:
				node.op_type = "int"
			elif left_type == var.UINT_STRUCT:
				node.op_type = "uint"
			elif left_type == var.FLOAT_STRUCT:
				node.op_type = "float"
			else:
				raise CheckingError(f"{node.op} requires numeric operands.")

			node.eptype = left_type

		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		
		node.operand = self._visit(node.operand)
		operand_type = node.operand.eptype


		if node.op == UnaryOpType.Not and operand_type != var.BOOL_STRUCT:
			raise CheckingError(f"Unary {node.op} requires a bool operand.")

		if node.op == UnaryOpType.BitNot and operand_type not in (var.INT_STRUCT, var.UINT_STRUCT):
			raise CheckingError(f"Unary {node.op} requires an int/uint operand.")

		if node.op == UnaryOpType.Negate:
			if operand_type == var.INT_STRUCT:
				node.op_type = "int"
			elif operand_type == var.FLOAT_STRUCT:
				node.op_type = "float"
			else: 
				raise CheckingError(f"Unary {node.op} requires an int/float operand")

		node.eptype = var.BOOL_STRUCT if node.op == UnaryOpType.Not else operand_type

		return node


	def _visitCall(self, node: Node.Call):

		node.callee = self._visit(node.callee)

		func_sym = node.callee.refers

		if not isinstance(func_sym, sym.Function):
			raise CheckingError(f"{node.callee} is not callable.")

		if len(node.args) != len(func_sym.arguments):
			raise CheckingError(
				f"Function {func_sym.name} expects {len(func_sym.arguments)} arguments, "
				f"got {len(node.args)}."
			)

		assert func_sym.returns
		
		for index, (arg, parameter) in enumerate(zip(node.args, func_sym.arguments), start=1):
			node.args[index - 1] = self._visit(arg)

			assert arg.eptype
			assert parameter.type

			if arg.eptype != parameter.type:
				raise CheckingError(
					f"{arg.eptype} is not assignable to {parameter.type} "
					f"in argument {index} to {func_sym.name}."
				)

		node.eptype = func_sym.returns

		return node


	def _visitReturn(self, node: Node.Return):
		
		if self.current_func_sym is None:
			raise CheckingError("Return outside of function.")

		assert self.current_func_sym.returns

		if node.value is None:
			if self.current_func_sym.returns != var.NONE_STRUCT:
				raise CheckingError(f"Function {self.current_func_sym.name} must return a value.")

		else:
			self._visit(node.value)
			if node.value.eptype != self.current_func_sym.returns:
				raise CheckingError(
					f"{node.value} is not assignable to {self.current_func_sym.returns} "
					f"in return from {self.current_func_sym.name}."
				)

		return node


	def _visitTypeCast(self, node: Node.TypeCast):

		self._visit(node.value)
		expr_type = node.value.eptype

		self._visit(node.to_type)
		to_type = node.to_type.refers

		assert expr_type is not None
		assert isinstance(to_type, sym.Struct)
		
		kind = classify_conversion(expr_type, to_type)
		node.kind = kind

		if kind is None:
			raise CheckingError(f"{expr_type} is not assignable to {to_type.name}.")

		node.eptype = to_type
		return node


	def _visitNamespaceAccess(self, node: Node.NamespaceAccess):

		self._visit(node.namespace)
		self._visit(node.member)

		if isinstance(node.refers, sym.Variable):
			node.eptype = node.member.eptype

		return node


	def _visitMemberAccess(self, node: Node.MemberAccess):
		
		assert node.refers

		self._visit(node.parent)
		self._visit(node.member)

		if isinstance(node.refers, sym.Variable):
			node.eptype = node.member.eptype
		
		return node


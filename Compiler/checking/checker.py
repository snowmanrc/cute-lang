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
		self._first_pass: bool = True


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


	# def _get_expr_type(self, expression: Node.Expression, context: str) -> sym.Struct:
	# 	if not isinstance(expression, Node.Identifier):
	# 		raise CheckingError(f"{context} must name a struct type.")
	# 	type_symbol = expression.refers
	# 	if not isinstance(type_symbol, sym.Struct):
	# 		raise CheckingError(f"{expression.value} is not a valid {context}.")
	# 	return type_symbol


	def _typeof(self, symbol: sym.Symbol) -> sym.Type:
		"Returns the 'type' of any symbol for type checking."
		if isinstance(symbol, sym.Function):
			assert symbol.returns
			return symbol.returns
		elif isinstance(symbol, sym.Variable):
			assert symbol.type
			return symbol.type
		else:
			assert isinstance(symbol, sym.Struct)
			return sym.Type(symbol)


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

		for index, decl in enumerate(node.params):
			node.params[index] = self._visit(decl)
		
		self._visit(node.return_type)

		if self._first_pass:

			for parameter in node.params:

				assert parameter.refers
				assert parameter.type
				assert isinstance(parameter.type.refers, sym.Struct)

				parameter.refers.type = sym.Type(parameter.type.refers)

			self._visit(node.return_type)
			assert isinstance(node.return_type.refers, sym.Struct) 
			node.symbol.returns = sym.Type(node.return_type.refers)

			self._pop_child_symtable()
			return node


		self.current_func_sym = node.symbol

		if not isinstance(node.return_type.refers, sym.Struct):
			raise CheckingError(f"{node.return_type.result} is not a valid type.")

		self.current_func_sym.returns = sym.Type(node.return_type.refers)

		node.body = self._visit(node.body)

		self._pop_child_symtable()

		return node


	def _visitStruct(self, node: Node.Struct):

		assert node.symbol

		for index, member in enumerate(node.fields):
			node.fields[index] = self._visit(member)

		return node


	def _visitBlock(self, node: Node.Block):

		self._add_child_symtable(node.symtable)

		for index, stmt in enumerate(node.statements):
			node.statements[index] = self._visit(stmt)

		node.result = node.statements[-1].result

		self._pop_child_symtable()

		return node


	def _visitIf(self, node: Node.If):
		node.condition = self._visit(node.condition)

		if node.condition.result != sym.Type(var.BOOL_STRUCT):
			raise CheckingError("if condition must be bool.")

		node.then_branch = self._visit(node.then_branch)
		if node.else_branch:
			node.else_branch = self._visit(node.else_branch)

		# todoo: fix the type matching for the if branches

		node.result = node.then_branch.result

		return node


	def _visitWhile(self, node: Node.While):
		node.condition = self._visit(node.condition)

		if node.condition.result != sym.Type(var.BOOL_STRUCT):
			raise CheckingError("if condition must be bool.")

		node.body = self._visit(node.body)
		return node


	def _visitFor(self, node: Node.For):
		self._add_child_symtable(node.symtable)

		node.init = self._visit(node.init)
		node.condition = self._visit(node.condition)

		if node.condition.result != sym.Type(var.BOOL_STRUCT):
			raise CheckingError("if condition must be bool.")

		node.step = self._visit(node.step)
		node.body = self._visit(node.body)

		self._pop_child_symtable()

		return node


	def _visitDeclaration(self, node: Node.Declaration):
		assert node.refers

		if node.type is not None:
			self._visit(node.type)
			type_sym = node.type.refers
			if not isinstance(type_sym, sym.Struct):
				raise CheckingError(f"Expected type to be a Struct, not {type_sym}.")
			node.refers.type = sym.Type(type_sym)

		if node.value is not None:
			node.value = self._visit(node.value)
			value_type = node.value.result
			assert isinstance(value_type, sym.Type)
			if node.refers.type is None:
				node.refers.type = value_type
			elif value_type != node.refers.type:
				raise CheckingError(
					f"{value_type} is not assignable to {node.refers.type} "
					f"in declaration of {node.name}."
				)

		if node.refers.type is None:
			raise CheckingError(f"Declaration of {node.name} needs a type or an initializer.")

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

		node.result = sym.Type(s)

		return node


	def _visitIdentifier(self, node: Node.Identifier):

		assert node.refers

		# if the identifier refers to a variable then that means
		# that the VALUE of the variable is what we are working with

		if isinstance(node.refers, sym.Variable):
			assert node.refers.type
			node.result = node.refers.type 
		else:
			node.result = sym.Type(var.NONE_STRUCT)

		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):
		node.left = self._visit(node.left)
		node.right = self._visit(node.right)

		right_type = node.right.result
		left_type = node.left.result

		assert isinstance(right_type, sym.Type)
		assert isinstance(left_type, sym.Type)

		# also not really happy about the implementation of this.

		if right_type != left_type:
			raise CheckingError(f"Cannot perform {node.op} between {node.left} and {node.right}.")

		if node.op == BinaryOpType.Assign:
			if not isinstance(node.left, Node.Identifier): # this should instead check for whether lhs is a Variable symbol todo
				raise CheckingError("The left side of an assignment must be a variable.")
			node.result = right_type

		elif node.op == BinaryOpType.Access:
			node.result = sym.Type(var.BOOL_STRUCT)

		elif node.op in (
			BinaryOpType.Eq,
			BinaryOpType.Neq,
			BinaryOpType.Lt,
			BinaryOpType.Lte,
			BinaryOpType.Gt,
			BinaryOpType.Gte,
		):
			node.result = sym.Type(var.BOOL_STRUCT)

		elif node.op in (BinaryOpType.And, BinaryOpType.Or):
			if left_type.struct is not var.BOOL_STRUCT or right_type.struct is not var.BOOL_STRUCT:
				raise CheckingError(f"{node.op} requires bool operands.")
			node.result = sym.Type(var.BOOL_STRUCT)

		else:
			if left_type.struct is var.INT_STRUCT:
				node.op_type = "int"
			elif left_type.struct is var.UINT_STRUCT:
				node.op_type = "uint"
			elif left_type.struct is var.FLOAT_STRUCT:
				node.op_type = "float"
			else:
				raise CheckingError(f"{node.op} requires numeric operands.")

			node.result = left_type

		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		node.operand = self._visit(node.operand)
		operand_type = node.operand.result

		assert isinstance(operand_type, sym.Type)

		# also not really happy about the implementation of this.

		if node.op == UnaryOpType.Not and operand_type.struct is not var.BOOL_STRUCT:
			raise CheckingError(f"Unary {node.op} requires a bool operand.")

		if node.op == UnaryOpType.BitNot and operand_type.struct not in (var.INT_STRUCT, var.UINT_STRUCT):
			raise CheckingError(f"Unary {node.op} requires an int/uint operand.")

		if node.op == UnaryOpType.Negate:
			if operand_type.struct is var.INT_STRUCT:
				node.op_type = "int"
			elif operand_type.struct is var.FLOAT_STRUCT:
				node.op_type = "float"
			else: 
				raise CheckingError(f"Unary {node.op} requires an int/float operand")

		node.result = sym.Type(var.BOOL_STRUCT) if node.op == UnaryOpType.Not else operand_type

		return node


	def _visitCall(self, node: Node.Call):

		node.callee = self._visit(node.callee)

		func_sym = node.callee.refers # type: ignore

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
			assert arg.result
			assert parameter.type
			argument_type = arg.result
			if argument_type != parameter.type:
				raise CheckingError(
					f"{argument_type} is not assignable to {parameter.type} "
					f"in argument {index} to {func_sym.name}."
				)

		node.result = func_sym.returns

		return node


	def _visitReturn(self, node: Node.Return):
		if self.current_func_sym is None:
			raise CheckingError("Return outside of function.")

		assert self.current_func_sym.returns

		if node.value is None:
			if self.current_func_sym.returns.struct is not var.NONE_STRUCT:
				raise CheckingError(f"Function {self.current_func_sym.name} must return a value.")

		else:
			node.value = self._visit(node.value)
			value_type = node.value.result
			if value_type != self.current_func_sym.returns:
				raise CheckingError(
					f"{value_type} is not assignable to {self.current_func_sym.returns} "
					f"in return from {self.current_func_sym.name}."
				)

		return node


	def _visitTypeCast(self, node: Node.TypeCast):

		self._visit(node.value)
		expr_type = node.value.result

		self._visit(node.to_type)
		to_type = node.to_type.refers

		assert isinstance(expr_type, sym.Type)
		assert isinstance(to_type, sym.Struct)
		
		kind = classify_conversion(expr_type.struct, to_type)
		node.kind = kind

		if kind is None:
			raise CheckingError(f"{expr_type} is not assignable to {to_type.name}.")

		node.result = sym.Type(to_type)
		return node


	def _visitNamespaceAccess(self, node: Node.NamespaceAccess):
		assert node.refers

		if isinstance(node.refers, sym.Variable):
			node.result = node.refers.type 
		else:
			node.result = sym.Type(var.NONE_STRUCT)

		return node


	def _visitMemberAccess(self, node: Node.MemberAccess):
		assert node.refers

		if isinstance(node.refers, sym.Variable):
			node.result = node.refers.type 
		else:
			node.result = sym.Type(var.NONE_STRUCT)
		
		return node


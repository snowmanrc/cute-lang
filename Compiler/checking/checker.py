from Compiler.error import CheckingError
from typing import Optional

from Compiler.parsing.nodes import Node, NodeType, NodeVisitor
from Compiler.parsing.op import BinaryOpType, UnaryOpType
import Compiler.resolution.primitives as prim
import Compiler.resolution.symbols as sym

from Compiler.checking.conversions import CastKind, classify_conversion


class TypeChecker(NodeVisitor):


	def __init__(self) -> None:
		super().__init__()
		self.program: Node.Program
		self.current_symtable: sym.SymbolTable

		self.symbol_stack: list[sym.Symbol] = []

		self.current_func_sym: Optional[sym.Function] = None
		self.first_pass: bool = True


	def check(self, program: Node.Program):
		self.program = program

		self.first_pass = True
		self._visitProgram(self.program)

		self.first_pass = False
		self._visitProgram(self.program)


	def _visit(self, node: NodeType) -> NodeType:
		return super()._visit(node)


	def _popSymbol(self) -> sym.Symbol:
		if not self.symbol_stack:
			raise CheckingError("Type checker expression stack is empty.")
		return self.symbol_stack.pop()


	def _getExpressionType(self, expression: Node.Expression, context: str) -> sym.Struct:
		if not isinstance(expression, Node.Identifier):
			raise CheckingError(f"{context} must name a struct type.")
		type_symbol = expression.refers
		if not isinstance(type_symbol, sym.Struct):
			raise CheckingError(f"{expression.value} is not a valid {context}.")
		return type_symbol


	def typeof(self, symbol: sym.Symbol) -> sym.Struct:
		"Returns the 'type' of any symbol."
		if isinstance(symbol, sym.Function):
			assert symbol.returns
			return symbol.returns
		elif isinstance(symbol, sym.Variable):
			assert symbol.type
			return symbol.type
		else:
			assert isinstance(symbol, sym.Struct)
			return symbol


	def _visitProgram(self, node: Node.Program):

		self.symbol_stack.clear()
		self.current_symtable = node.symtable

		for source in node.sources.values():
			self._visit(source)

		return node


	def _visitSource(self, node: Node.Source):
		for index, artifact in enumerate(node.artifacts):
			node.artifacts[index] = self._visit(artifact)
		return node


	def _visitCompilerDirective(self, node: Node.CompilerDirective):
		return node


	def _visitNamespace(self, node: Node.Namespace):
		self.current_symtable = node.symtable.set_parent(self.current_symtable)
		for index, artifact in enumerate(node.artifacts):
			node.artifacts[index] = self._visit(artifact)
		self.current_symtable = self.current_symtable.get_parent()
		return node


	def _visitFunction(self, node: Node.Function):

		self.current_symtable = node.symtable.set_parent(self.current_symtable)

		assert node.symbol

		if self.first_pass:

			for parameter in node.params:
				assert parameter.refers
				assert parameter.type
				parameter.refers.type = self._getExpressionType(
					parameter.type,
					f"parameter type for {parameter.name}",
				)

			node.symbol.returns = self._getExpressionType(
				node.return_type,
				f"return type for {node.name}",
			)

			self.current_symtable = self.current_symtable.get_parent()
			return node

		self.current_func_sym = node.symbol

		for index, decl in enumerate(node.params):
			node.params[index] = self._visit(decl)

		node.return_type = self._visit(node.return_type)
		symbol = self._popSymbol()

		if not isinstance(symbol, sym.Struct):
			raise CheckingError(f"{symbol} is not a valid type.")

		self.current_func_sym.returns = symbol

		node.body = self._visit(node.body)

		self.current_symtable = self.current_symtable.get_parent()

		return node


	def _visitStruct(self, node: Node.Struct):

		assert node.symbol

		for index, member in enumerate(node.fields):
			node.fields[index] = self._visit(member)

		return node


	def _visitBlock(self, node: Node.Block):

		self.current_symtable = node.symtable.set_parent(self.current_symtable)

		for index, stmt in enumerate(node.statements):
			node.statements[index] = self._visit(stmt)

		node.result = node.statements[-1].result

		self.current_symtable = self.current_symtable.get_parent()

		return node


	def _visitIf(self, node: Node.If):
		node.condition = self._visit(node.condition)
		condition = self.typeof(self._popSymbol())

		if condition is not prim.BOOL_STRUCT:
			raise CheckingError("if condition must be bool.")

		node.then_branch = self._visit(node.then_branch)
		if node.else_branch:
			node.else_branch = self._visit(node.else_branch)

		# todoo: fix the type matching for the if branches

		node.result = node.then_branch.result

		return node


	def _visitWhile(self, node: Node.While):
		node.condition = self._visit(node.condition)
		condition = self.typeof(self._popSymbol())

		if condition is not prim.BOOL_STRUCT:
			raise CheckingError("while condition must be bool.")

		node.body = self._visit(node.body)
		return node


	def _visitFor(self, node: Node.For):
		self.current_symtable = node.symtable.set_parent(self.current_symtable)
		node.init = self._visit(node.init)
		node.condition = self._visit(node.condition)
		condition = self.typeof(self._popSymbol())

		if condition is not prim.BOOL_STRUCT:
			raise CheckingError("for condition must be bool.")

		node.step = self._visit(node.step)
		node.body = self._visit(node.body)
		self.current_symtable = node.symtable.get_parent()
		return node


	def _visitDeclaration(self, node: Node.Declaration):
		assert node.refers

		if node.type is not None:
			node.type = self._visit(node.type)
			type_sym = self._popSymbol()
			if not isinstance(type_sym, sym.Struct):
				raise CheckingError(f"Expected type to be a Struct, not {type_sym}.")
			node.refers.type = type_sym

		if node.value is not None:
			node.value = self._visit(node.value)
			value_sym = self._popSymbol()
			value_type = self.typeof(value_sym)
			if node.refers.type is None:
				node.refers.type = value_type
			elif value_type is not node.refers.type:
				raise CheckingError(
					f"{value_type.name} is not assignable to {node.refers.type.name} "
					f"in declaration of {node.name}."
				)

		if node.refers.type is None:
			raise CheckingError(f"Declaration of {node.name} needs a type or an initializer.")

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):
		return node


	def _visitLiteral(self, node: Node.Literal):
		
		match node.type:
			case "int":    node.result =  prim.INT_STRUCT
			case "float":  node.result =  prim.FLOAT_STRUCT
			case "bool":   node.result =  prim.BOOL_STRUCT
			case "char":   node.result =  prim.CHAR_STRUCT
			case "string": node.result =  prim.DBR_STRUCT

		self.symbol_stack.append(node.result)

		return node


	def _visitIdentifier(self, node: Node.Identifier):

		assert node.refers

		if isinstance(node.refers, sym.Struct):
			node.result = node.refers # not really happy about this

		self.symbol_stack.append(node.refers)

		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):
		node.left = self._visit(node.left)
		node.right = self._visit(node.right)

		right_type = self.typeof(self._popSymbol())
		left_type = self.typeof(self._popSymbol())

		if right_type is not left_type:
			raise CheckingError(f"Cannot perform {node.op} between {node.left} and {node.right}.")

		if node.op == BinaryOpType.Assign:
			if not isinstance(node.left, Node.Identifier): # this should instead check for whether lhs is a Variable symbol todo
				raise CheckingError("The left side of an assignment must be a variable.")
			node.result = right_type
			self.symbol_stack.append(right_type)

		elif node.op == BinaryOpType.Access:
			node.result = prim.BOOL_STRUCT
			self.symbol_stack.append(left_type)

		elif node.op in (
			BinaryOpType.Eq,
			BinaryOpType.Neq,
			BinaryOpType.Lt,
			BinaryOpType.Lte,
			BinaryOpType.Gt,
			BinaryOpType.Gte,
		):
			node.result = prim.BOOL_STRUCT
			self.symbol_stack.append(prim.BOOL_STRUCT)

		elif node.op in (BinaryOpType.And, BinaryOpType.Or):
			if left_type is not prim.BOOL_STRUCT or right_type is not prim.BOOL_STRUCT:
				raise CheckingError(f"{node.op} requires bool operands.")
			node.result = prim.BOOL_STRUCT
			self.symbol_stack.append(prim.BOOL_STRUCT)

		else:
			if left_type is prim.INT_STRUCT:
				node.op_type = "int"
			elif left_type is prim.UINT_STRUCT:
				node.op_type = "uint"
			elif left_type is prim.FLOAT_STRUCT:
				node.op_type = "float"
			else:
				raise CheckingError(f"{node.op} requires numeric operands.")

			node.result = prim.BOOL_STRUCT
			self.symbol_stack.append(left_type)

		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		node.operand = self._visit(node.operand)
		operand = self._popSymbol()

		operand_type = self.typeof(operand)

		if node.op is UnaryOpType.Not and operand_type is not prim.BOOL_STRUCT:
			raise CheckingError(f"Unary {node.op} requires a bool operand.")

		if node.op is UnaryOpType.BitNot and operand_type not in (prim.INT_STRUCT, prim.UINT_STRUCT):
			raise CheckingError(f"Unary {node.op} requires an int/uint operand.")

		if node.op is UnaryOpType.Negate:
			if operand_type is prim.INT_STRUCT:
				node.op_type = "int"
			elif operand_type is prim.FLOAT_STRUCT:
				node.op_type = "float"
			else: 
				raise CheckingError(f"Unary {node.op} requires an int/float operand")

		node.result = prim.BOOL_STRUCT if node.op is UnaryOpType.Not else operand_type
		self.symbol_stack.append(node.result)

		return node


	def _visitCall(self, node: Node.Call):

		node.callee = self._visit(node.callee)

		func_sym = self._popSymbol()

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
			argument = self._popSymbol()
			assert parameter.type
			argument_type = self.typeof(argument)
			if argument_type is not parameter.type:
				raise CheckingError(
					f"{argument_type.name} is not assignable to {parameter.type.name} "
					f"in argument {index} to {func_sym.name}."
				)

		node.result = func_sym.returns
		self.symbol_stack.append(func_sym.returns)

		return node


	def _visitReturn(self, node: Node.Return):
		if self.current_func_sym is None:
			raise CheckingError("Return outside of function.")

		assert self.current_func_sym.returns

		if node.value is None:
			if self.current_func_sym.returns is not prim.NONE_STRUCT:
				raise CheckingError(f"Function {self.current_func_sym.name} must return a value.")

		else:
			node.value = self._visit(node.value)
			value = self._popSymbol()
			value_type = self.typeof(value)
			if value_type is not self.current_func_sym.returns:
				raise CheckingError(
					f"{value_type.name} is not assignable to {self.current_func_sym.returns.name} "
					f"in return from {self.current_func_sym.name}."
				)

		return node


	def _visitTypeCast(self, node: Node.TypeCast):

		self._visit(node.value)
		expr_type = self.typeof(self._popSymbol())

		self._visit(node.to_type)
		to_type = self.typeof(self._popSymbol())
		
		kind = classify_conversion(expr_type, to_type)
		node.kind = kind

		if kind is None:
			raise CheckingError(
				f"{expr_type.name} is not assignable to {to_type.name}."
			)

		node.result = to_type
		self.symbol_stack.append(to_type)
		return node


	def _visitNamespaceAccess(self, node: Node.NamespaceAccess):
		assert node.refers

		if isinstance(node.refers, sym.Variable):
			node.result = node.refers.type 

		self.symbol_stack.append(node.refers)
		return node


	def _visitMemberAccess(self, node: Node.MemberAccess):
		assert node.refers

		if isinstance(node.refers, sym.Variable):
			node.result = node.refers.type 

		self.symbol_stack.append(node.refers)
		
		return node


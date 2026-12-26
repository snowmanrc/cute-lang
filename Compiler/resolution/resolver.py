from Compiler.error import ResolutionError
from typing import Optional

from Compiler.parsing.basenode import NodeBase
from Compiler.parsing.nodes import Node, NodeVisitor
from Compiler.parsing.op import BinaryOpType
from Compiler.resolution import var
from Compiler.resolution.primitives import PRIMTIVES
import Compiler.resolution.symbols as sym


class Resolver(NodeVisitor):
	"Performs name resolution on the program."

	def __init__(self) -> None:
		super().__init__()
		self.program: Node.Program
		self.current_symtable: sym.SymbolTable = sym.SymbolTable()
		self.first_pass: bool = True
		self.in_builtin_context: bool = False
		self.callee_context: bool = False


	def resolve(self, program: Node.Program):
		"Resolves all symbols inside program."

		self.program = program

		self.first_pass = True
		self._visitProgram(program)

		self.first_pass = False
		self._visitProgram(program)


	def _visitProgram(self, node: Node.Program):

		self.current_symtable = node.symtable

		self.current_symtable.update(
			{p.name:p for p in PRIMTIVES}
		)
	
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

		if self.first_pass:
			symbol = sym.Namespace(node.name, node.symtable) # references the same table
			self.current_symtable[node.name] = symbol

		self.current_symtable = node.symtable.set_parent(self.current_symtable)

		for artifact in node.artifacts:
			self._visit(artifact)

		self.current_symtable = self.current_symtable.get_parent()
		return node


	def _visitFunction(self, node: Node.Function):

		if self.first_pass:

			if node.name in self.current_symtable:
				raise ResolutionError(f"Redefinition of function: {node.name}")

			node.symbol = sym.Function()
			node.symbol.name = node.name

			if self.current_symtable is self.program.symtable and node.name == var.ENTRYPOINT_FUNC_NAME:
				node.symbol.is_entrypoint = True

			self.current_symtable[node.name] = node.symbol

		self.current_symtable = node.symtable.set_parent(self.current_symtable)

		for decl in node.params:
			self._visit(decl)

		if self.first_pass:
			assert node.symbol
			node.symbol.arguments = [decl.symbol for decl in node.params if decl.symbol]

		self._visit(node.return_type)
		self._visit(node.body)

		self.current_symtable = self.current_symtable.get_parent()

		return node


	def _visitStruct(self, node: Node.Struct):

		if self.first_pass:

			if node.name in self.current_symtable:
				raise ResolutionError(f"Identifier already defined within scope: {node.name}")

			node.symbol = sym.Struct()
			node.symbol.name = node.name
			node.symbol.primitive = node.virtual

			self.current_symtable[node.symbol.name] = node.symbol

		assert node.symbol

		for member in node.fields:
			self._visit(member)
			assert member.symbol
			node.symbol.fields[member.symbol.name] = member.symbol

		return node


	def _visitBlock(self, node: Node.Block):

		self.current_symtable = node.symtable.set_parent(self.current_symtable)

		for stmt in node.statements:
			self._visit(stmt)

		self.current_symtable = self.current_symtable.get_parent()

		return node


	def _visitIf(self, node: Node.If):
		self._visit(node.condition)
		self._visit(node.then_branch)
		if node.else_branch:
			self._visit(node.else_branch)
		return node


	def _visitWhile(self, node: Node.While):
		self._visit(node.condition)
		self._visit(node.body)
		return node


	def _visitFor(self, node: Node.For):
		self.current_symtable = node.symtable.set_parent(self.current_symtable)
		self._visit(node.init)
		self._visit(node.condition)
		self._visit(node.step)
		self._visit(node.body)
		self.current_symtable = node.symtable.get_parent()
		return node


	def _visitDeclaration(self, node: Node.Declaration):

		if self.first_pass:

			if node.name in self.current_symtable:
				raise ResolutionError(f"Identifier already defined within scope: {node.name}")

			node.symbol = sym.Variable()
			node.symbol.name = node.name

			self.current_symtable[node.name] = node.symbol

		if node.type is not None:
			self._visit(node.type)

		if node.value is not None:
			self._visit(node.value)

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):
		# fix for now, we want the builtin handler to handle errors
		self.in_builtin_context = True
		for arg in node.args:
			self._visit(arg)
		self.in_builtin_context = False
		return node


	def _visitLiteral(self, node: Node.Literal):
		return node


	def _visitIdentifier(self, node: Node.Identifier):
		if not self.first_pass:
			symbol = self.current_symtable.recursive_get(node.value, default=None)
			if symbol is None and not self.in_builtin_context:
				raise ResolutionError(f"Unknown identifier: {node.value}")
			node.refers = symbol
		return node


	def _visitBinaryOp(self, node: Node.BinaryOp):
		self._visit(node.left)
		self._visit(node.right)
		return node


	def _visitUnaryOp(self, node: Node.UnaryOp):
		self._visit(node.operand)
		return node


	def _visitCall(self, node: Node.Call):
		self._visit(node.callee)

		for arg in node.args:
			self._visit(arg)

		return node


	def _visitReturn(self, node: Node.Return):
		if node.value is not None:
			self._visit(node.value)
		return node


	def _visitTypeCast(self, node: Node.TypeCast):
		self._visit(node.value)
		self._visit(node.to_type)
		return node


	def _visitNamespaceAccess(self, node: Node.NamespaceAccess):

		self._visit(node.namespace)

		if self.first_pass:
			return node 

		if node.namespace.refers is None:
			raise ResolutionError("Nameppace not found")
		
		if not isinstance(node.namespace.refers, sym.Namespace):
			raise ResolutionError("Namespace access only works on namespaces")

		symbol = node.namespace.refers

		if node.member.value not in symbol.symtable:
			raise ResolutionError("unknwon memeber")

		node.member.refers = symbol.symtable[node.member.value]
		node.refers = node.member.refers

		return node


	def _visitMemberAccess(self, node: Node.MemberAccess):

		if self.first_pass:
			self._visit(node.parent)
			node.refers = node.parent.refers
			
		return node


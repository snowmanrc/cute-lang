from typing import Optional

from Compiler.parsing.op import BinaryOpType
from Compiler.parsing.basenode import NodeBase
from Compiler.parsing.nodes import Node, NodeVisitor

from Compiler.resolution import var
import Compiler.resolution.symbols as sym

from Compiler.error import ResolutionError


class Resolver(NodeVisitor):
	"Performs name resolution on the program."

	def __init__(self) -> None:
		super().__init__()
		self._root_symtable: sym.SymbolTable | None = None
		self._current_symtable: sym.SymbolTable | None = None

		# the root symbol table is used to determine whether the current symbol table is the root symbol table or not

		self._first_pass: bool = True

		self._in_builtin_context: bool = False
		self._callee_context: bool = False


	def _add_child_symtable(self, symtable: sym.SymbolTable):
		"Add a symbol table as the child of the current symbol table and set the current to child."

		if self._current_symtable is not None:
			symtable.set_parent(self._current_symtable)
		self._current_symtable = symtable


	def _pop_child_symtable(self):
		"Pop a child symbol table and set current to parent"

		if self._current_symtable is None:
			raise ResolutionError("Current Symbol Table is None, cannot pop child off it. [unexpected]")

		self._current_symtable = self._current_symtable.parent


	def _get_symtable(self) -> sym.SymbolTable:
		"Get the current symbol table if available."

		if self._current_symtable is None:
			raise ResolutionError("Current Symbol Table is None [unexpected]")
		return self._current_symtable

	
	def resolve(self, program: Node.Program):
		"Resolves all symbols inside program."

		self._root_symtable = program.root_source.symtable

		# note that  a second pass is required for the resolution of symbols that are referred before their declaration

		self._first_pass = True
		self._visitProgram(program)

		self._first_pass = False
		self._visitProgram(program)


	def _visitProgram(self, node: Node.Program):

		self._add_child_symtable(node.symtable)

		# injecting builtin types at the root level
		self._get_symtable().update({p.name:p for p in var.BUILTIN_TYPES})

		for src in node.sources.values():
			self._visit(src)

		self._pop_child_symtable()

		return node


	def _visitSource(self, node: Node.Source):

		for src in node.loaded_sources:
			self._add_child_symtable(src.symtable)

		self._add_child_symtable(node.symtable)

		for artifact in node.artifacts:
			self._visit(artifact)

		self._pop_child_symtable()

		for src in node.loaded_sources:
			self._pop_child_symtable()

		return node


	def _visitCompilerDirective(self, node: Node.CompilerDirective):
		return node


	def _visitNamespace(self, node: Node.Namespace):

		if self._first_pass:
			symbol = sym.Namespace(node.name, node.symtable) # references the same table
			self._get_symtable()[node.name] = symbol

		self._add_child_symtable(node.symtable)

		for artifact in node.artifacts:
			self._visit(artifact)

		self._pop_child_symtable()
		return node


	def _visitFunction(self, node: Node.Function):

		# only define the function symbol at the first pass

		if self._first_pass:

			if node.name in self._get_symtable():
				raise ResolutionError(f"Redefinition of function: {node.name}")

			node.symbol = sym.Function()
			node.symbol.name = node.name

			if self._get_symtable() is self._root_symtable and node.name == var.ENTRYPOINT_FUNC_NAME:
				node.symbol.is_entrypoint = True

			self._get_symtable()[node.name] = node.symbol

		else:

			self._add_child_symtable(node.symtable)

			arguments = []
			for decl in node.params:
				self._visit(decl)
				assert isinstance(decl.refers, sym.Variable) # decl will always refer to a variable 
				arguments.append(decl.refers)

			assert node.symbol
			node.symbol.arguments = arguments

			self._visit(node.return_type)
			self._visit(node.body)

			self._pop_child_symtable()

		return node


	def _visitStruct(self, node: Node.Struct):

		# defines the struct symbol only in the first pass

		if self._first_pass:

			if node.name in self._get_symtable():
				raise ResolutionError(f"Identifier already defined within scope: {node.name}")

			node.symbol = sym.Struct()
			node.symbol.name = node.name
			node.symbol.primitive = node.virtual

			self._get_symtable()[node.symbol.name] = node.symbol


		assert node.symbol

		for member in node.fields:
			self._visit(member)
			assert isinstance(member.refers, sym.Variable)
			node.symbol.fields[member.refers.name] = member.refers

		return node


	def _visitBlock(self, node: Node.Block):

		self._add_child_symtable(node.symtable)

		for stmt in node.statements:
			self._visit(stmt)

		self._pop_child_symtable()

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

		self._add_child_symtable(node.symtable)

		self._visit(node.init)
		self._visit(node.condition)
		self._visit(node.step)
		self._visit(node.body)

		self._pop_child_symtable()

		return node


	def _visitDeclaration(self, node: Node.Declaration):

		# variables only defined in the second pass
		# the reason for this is that we do not want to refer the variable BEFORE it is defined
		# which is what the first_pass solves for functions, structs and namespaces
		# but we don't want the same to work for variables so variables are defined in the second pass
		# which naturally allows "use-before-define" errors to be raised
		
		if self._first_pass:
			return node


		if node.name in self._get_symtable():
			raise ResolutionError(f"Identifier already defined within scope: {node.name}")

		node.refers = sym.Variable()
		node.refers.name = node.name

		self._get_symtable()[node.name] = node.refers

		if node.type is not None:
			self._visit(node.type)

		if node.value is not None:
			self._visit(node.value)

		return node


	def _visitBuiltinCommand(self, node: Node.BuiltinCommand):

		# fix for now, we want the builtin handler to handle errors
		# in case of an unknown identifier
		self._in_builtin_context = True

		for arg in node.args:
			self._visit(arg)

		self._in_builtin_context = False

		return node


	def _visitLiteral(self, node: Node.Literal):
		return node


	def _visitIdentifier(self, node: Node.Identifier):

		# all identifiers are resolved only in the second pass 
		# so that it is in ensured that all symbols that are present have been resolved

		if not self._first_pass:
			symbol = self._get_symtable().recursive_get(node.value, default=None)
			if symbol is None and not self._in_builtin_context:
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

		if self._first_pass:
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

		if self._first_pass:
			self._visit(node.parent)
			node.refers = node.parent.refers
			
		return node


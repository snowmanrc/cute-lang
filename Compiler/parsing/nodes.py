from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Literal, Optional, TypeAlias, TypeVar, Union

from Compiler.checking.conversions import CastKind

from Compiler.parsing.op import BinaryOpType, UnaryOpType
from Compiler.parsing.basenode import NodeBase

import Compiler.resolution.symbols as sym


# the type can be NodeBase or any of its subclasses
NodeType = TypeVar("NodeType", bound=NodeBase)


class Node:
	"Contains all node types."


	@dataclass
	class Program(NodeBase):
		"""
		Root Node containing all source nodes. 
		The source nodes are stored as {path: Source}. 
		Duplicate source nodes should node be possible.
		"""
		sources: dict[str, Node.Source] # path to source node
		symtable: sym.SymbolTable = field(default_factory=sym.SymbolTable)
		# this symtable is temporary for now, causes all source node defintions to lie in the global
		# scope, this will be replaced by scoping later
		

	@dataclass
	class Source(NodeBase):
		"""
		Source node representing a single file. Contains all artifacts present in the file.
		Also stores a path to the file.
		"""
		path: Path
		artifacts: List[Node.Artifact]
		

	@dataclass
	class Artifact(NodeBase):
		"Anything that exists as a language entity"
		pass


	@dataclass
	class CompilerDirective(Artifact):
		"A directive for the compiler"
		name: str
		args: list["Node.Identifier | Node.Literal"]


	@dataclass
	class Namespace(Artifact):
		"Represents a namespace"
		name: str
		artifacts: List[Node.Artifact]
		symtable: sym.SymbolTable = field(default_factory=sym.SymbolTable)


	@dataclass
	class Function(Artifact):
		"Represents a function defintion and implementation"
		name: str
		params: List[Node.Declaration]
		body: Node.Block
		return_type: Node.ComplexIdentifier
		symbol: Optional[sym.Function] = None
		symtable: sym.SymbolTable = field(default_factory=sym.SymbolTable)


	@dataclass
	class Struct(Artifact):
		"Represents a Struct defintion"
		name: str
		virtual: bool
		fields: list[Node.Declaration]
		symbol: Optional[sym.Struct] = None


	@dataclass
	class Expression(Artifact):
		"Base Expression Node, everything in the lang is an expression."
		result: Optional[sym.Type] = field(default=None, kw_only=True)
		
	# result: the struct symbol of the expression result
	# refers: the explictit symbol that the expression points to (often for identifiers and access)


	@dataclass
	class Block(Expression):
		"Block expression containing other expressions, resolves to the last expression."
		statements: List[Node.Expression]
		symtable: sym.SymbolTable = field(default_factory=sym.SymbolTable)
		# last expression resolved is the value of the block


	@dataclass
	class If(Expression):
		"Conditional expression node, resolves to the expression of the block executed."
		condition: Node.Expression
		then_branch: Node.Block
		else_branch: Optional[Node.Block | Node.If] = None
		# resolves to the value of the block executed


	@dataclass
	class While(Expression):
		"Conditional based loop node, resolves to the expression of the block executed at the last iteration"
		condition: Node.Expression
		body: Node.Block
		# the value of the block at the last iteration


	@dataclass
	class For(Expression):
		"Range based loop node, resolves to the expression of the block executed at the last iteration"
		init: Node.Expression
		condition: Node.Expression
		step: Node.Expression
		body: Node.Block
		symtable: sym.SymbolTable = field(default_factory=sym.SymbolTable)
		# the value of the block at the last iteration


	@dataclass
	class Declaration(Expression):
		"Declares a variable, resolves to its value."
		name: str
		type: Optional[Node.ComplexIdentifier]
		value: Optional[Node.Expression]
		refers: Optional[sym.Variable] = None
		# the value of the variable itself IF its value is indicated, fails otherwise


	@dataclass
	class BuiltinCommand(Expression):
		"Compiler safety hatch."
		args: list[Node.Identifier]
		# always none


	@dataclass
	class Literal(Expression):
		"Literals Node"
		type: Literal["int", "float", "string", "char", "bool"]
		value: Union[int, float, str, bool]


	@dataclass
	class Identifier(Expression):
		"A single word, may refer to some symbol"
		value: str
		refers: Optional[sym.Symbol] = None


	@dataclass
	class BinaryOp(Expression):
		"Binary operator node between two expressions"
		op: BinaryOpType
		left: Node.Expression
		right: Node.Expression
		op_type: Literal["int", "uint", "float"] | None = None


	@dataclass
	class UnaryOp(Expression):
		"Binary operator node on an expression"
		op: UnaryOpType
		operand: Node.Expression
		op_type: Literal["int", "float"] | None = None # todo: improve


	@dataclass
	class Call(Expression):
		"Makes a function call"
		callee: Node.Expression
		args: List[Node.Expression]


	@dataclass
	class Return(Expression):
		"Returns from a function"
		value: Optional[Node.Expression] = None


	@dataclass
	class TypeCast(Expression):
		"Convert the type of a given expression to some other type"
		value: Node.Expression
		to_type: Node.ComplexIdentifier
		kind: CastKind | None = None


	@dataclass
	class MemberAccess(Expression):
		"Access the member of an object."
		parent: Node.Identifier | Node.MemberAccess
		member: Node.Identifier
		refers: Optional[sym.Symbol] = None # same as member's refers

		
	@dataclass
	class NamespaceAccess(Expression):
		"Access the member of a namespace"
		namespace: Node.Identifier | Node.NamespaceAccess
		member: Node.Identifier
		refers: Optional[sym.Symbol] = None # same as member's refers


	ComplexIdentifier: TypeAlias = NamespaceAccess | Identifier



class NodeVisitor(ABC):
	"Base Node Visitor to visit the AST"

	def _visit(self, node: NodeType) -> NodeType:
		method_name = f"_visit{node.__class__.__name__}"
		visitor_method = getattr(self, method_name, self._genericVisit)
		return visitor_method(node)  # type: ignore[return-value]


	def _genericVisit(self, node: NodeBase):
		raise NotImplementedError(
			f"No visit{node.__class__.__name__} method defined in {self.__class__.__name__}"
		)

	@abstractmethod
	def _visitProgram(self, node: Node.Program) -> NodeBase:
		pass


	@abstractmethod
	def _visitSource(self, node: Node.Source) -> NodeBase:
		pass


	@abstractmethod
	def _visitCompilerDirective(self, node: Node.CompilerDirective) -> NodeBase:
		pass


	@abstractmethod
	def _visitNamespace(self, node: Node.Namespace) -> NodeBase:
		pass


	@abstractmethod
	def _visitFunction(self, node: Node.Function) -> NodeBase:
		pass


	@abstractmethod
	def _visitStruct(self, node: Node.Struct) -> NodeBase:
		pass


	@abstractmethod
	def _visitBlock(self, node: Node.Block) -> NodeBase:
		pass


	@abstractmethod
	def _visitIf(self, node: Node.If) -> NodeBase:
		pass


	@abstractmethod
	def _visitWhile(self, node: Node.While) -> NodeBase:
		pass


	@abstractmethod
	def _visitFor(self, node: Node.For) -> NodeBase:
		pass


	@abstractmethod
	def _visitDeclaration(self, node: Node.Declaration) -> NodeBase:
		pass


	@abstractmethod
	def _visitBuiltinCommand(self, node: Node.BuiltinCommand) -> NodeBase:
		pass


	@abstractmethod
	def _visitLiteral(self, node: Node.Literal) -> NodeBase:
		pass


	@abstractmethod
	def _visitIdentifier(self, node: Node.Identifier) -> NodeBase:
		pass


	@abstractmethod
	def _visitBinaryOp(self, node: Node.BinaryOp) -> NodeBase:
		pass


	@abstractmethod
	def _visitUnaryOp(self, node: Node.UnaryOp) -> NodeBase:
		pass


	@abstractmethod
	def _visitCall(self, node: Node.Call) -> NodeBase:
		pass


	@abstractmethod
	def _visitReturn(self, node: Node.Return) -> NodeBase:
		pass


	@abstractmethod
	def _visitTypeCast(self, node: Node.TypeCast) -> NodeBase:
		pass


	@abstractmethod
	def _visitNamespaceAccess(self, node: Node.NamespaceAccess) -> NodeBase:
		pass


	@abstractmethod
	def _visitMemberAccess(self, node: Node.MemberAccess) -> NodeBase:
		pass


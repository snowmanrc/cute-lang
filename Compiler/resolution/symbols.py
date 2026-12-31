from typing import Optional
from dataclasses import dataclass, field

from Compiler.error import ResolutionError


@dataclass
class Symbol:

	# two symbols are equal ONLY if they are the same.
	def __eq__(self, value: object) -> bool:
		return self is value

	def __hash__(self) -> int:
		return id(self)
	


class SymbolTable(dict[str, Symbol]):
	"Extended dict class for parent/child symbol tables. Implements recursive getting of symbol as well."

	def __init__(self):
		self.parent: Optional[SymbolTable] = None


	def set_parent(self, table: SymbolTable) -> SymbolTable:
		"Set the parent of the table and returns self."
		self.parent = table
		return self


	def get_parent(self) -> SymbolTable:
		"Get the parent of the table, raises ValueError if no parent."
		if self.parent is None:
			raise ResolutionError("Symbol Table has no parent.")
		return self.parent


	def recursive_get(self, key: str, *, default: Symbol | None = None) -> Symbol | None:
		"Search the table and all its parents to get a symbol."
		current = self
		while current is not None:
			if key in current:
				return current[key]
			current = current.parent

		return default


	def get_last_added(self) -> Symbol | None:
		"Get the last symbol added."
		return next(reversed(self.items()))[1]


	def __str__(self) -> str:
		return super().__str__() + " -> " + self.parent.__str__()


@dataclass
class Variable(Symbol):
	"Symbol to represent a variable declaration."
	name: str = field(default_factory=str)
	type: Optional["Struct"] = None


@dataclass
class Function(Symbol):
	"Symbol to represent a function."
	name: str = field(default_factory=str)
	arguments: list[Variable] = field(default_factory=list)
	returns: Optional["Struct"] = None
	is_entrypoint: bool = False


@dataclass
class Struct(Symbol):
	"Symbol to represent a Struct defintion"
	name: str = field(default_factory=str)
	primitive: bool = False
	fields: dict[str, Variable] = field(default_factory=dict)

	def __hash__(self) -> int:
		return super().__hash__()



@dataclass
class Namespace(Symbol):
	"Symbol to represent a namespace."
	name: str = field(default_factory=str)
	symtable: SymbolTable = field(default_factory=SymbolTable)

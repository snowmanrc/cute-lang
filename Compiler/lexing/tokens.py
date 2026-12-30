from typing import Union
from enum import Enum, auto

from Compiler.error import LexingError

from Compiler.lexing.defintions import SymbolType, KeywordType, KEYWORD_MAP, SYMBOL_MAP

# Possible values of a Token
TokenValue = Union[int, float, bool, str, SymbolType, KeywordType, None]


class TokenType(Enum):
	"The possible types of tokens that can exist in the language."

	Int = auto()
	Hex = auto()
	Bin = auto()
	Float = auto()
	Bool = auto()
	Word = auto()
	String = auto()
	Char = auto()
	Symbol = auto()
	Keyword = auto()
	EOL = auto()
	EOF = auto()



class Token:
	"The smallest meaningful unit in the source."

	def __init__(
		self, 
		token_type: TokenType, 
		line: int = 1, 
		col: int = 1,
		length: int = 0, 
		value: TokenValue = None
		):
		
		self.type = token_type
		self.line = line
		self.col = col
		self.length = length
		self.value = value


	def extract[T](self, value_type: type[T]) -> T:
		"Get the value of the token if it is of the expected type"
		if not isinstance(self.value, value_type):
			raise LexingError(
				f"Expected token value of type {value_type.__name__}, got {type(self.value).__name__}"
			)
		return self.value


	def __repr__(self):
		return f"Token({self.type.name}, {self.value!r}, line={self.line}, col={self.col}, length={self.length})"

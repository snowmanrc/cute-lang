from enum import Enum


class KeywordType(Enum):
	"List of Keywords in cute-lang"

	Func = "func"
	Return = "return"
	Let = "let"
	Struct = "struct"
	Namespace = "namespace"
	BoolTrue = "true"
	BoolFalse = "false"
	While = "while"
	For = "for"
	If = "if"
	Else = "else"
	As = "as"
	Builtin = "__builtin__"


class SymbolType(Enum):
	"List of symbols in cute-lang"

	Plus = "+"
	Minus = "-"
	Star = "*"
	Slash = "/"
	LParen = "("
	RParen = ")"
	LBracket = "["
	RBracket = "]"
	LBrace = "{"
	RBrace = "}"
	Bang = "!"
	Equal = "="
	DEqual = "=="
	NEqual = "!="
	Gte = ">="
	Lte = "<="
	Lt = "<"
	Gt = ">"
	DoubleLt = "<<"
	DoubleGt = ">>"
	Percent = "%"
	Caret = "^"
	Tilde = "~"
	Amp = "&"
	Pipe = "|"
	DAmp = "&&"
	DPipe = "||"
	Colon = ":"
	DoubleColon = "::"
	Semicolon = ";"
	Comma = ","
	Dot = "."
	Hashtag = "#"
	Arrow = "->"
	At = "@"


# String to Enum Mapping for auto lexing
KEYWORD_MAP = {k.value: k for k in KeywordType}
SYMBOL_MAP = {s.value: s for s in SymbolType}

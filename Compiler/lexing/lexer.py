from Compiler.error import LexingError
from typing import Optional

from Compiler.lexing.stream import TokenStream
from Compiler.lexing.tokens import Token, TokenType
from Compiler.lexing.defintions import SymbolType, KeywordType, KEYWORD_MAP, SYMBOL_MAP


class Lexer:
	"Performs lexical analysis (fancy) and gives tokens."


	def __init__(self):
		self._source = ""
		self._length = len(self._source)
		self._pos = 0
		self._line = 1
		self._col = 1

	
	def tokenize(self, source: str) -> TokenStream:
		"Tokenizes the source."

		self._source = source
		self._length = len(self._source)
		self._pos = 0
		self._line = 1
		self._col = 1
		
		tokens = []
		while self._pos < self._length:
			ch = self._peek()
			start = self._pos
			line = self._line
			col = self._col

			# skip whitespace
			if ch in " \t\r": 
				self._advance()
				continue

			# newline counts as a statement ender
			if ch == "\n":
				self._advance()
				tokens.append(self._makeToken(TokenType.EOL, "\n", start, line, col))
				continue

			if ch == "/" and self._peek(1) == "/":
				self._skipComments()
				continue

			if ch == '"':
				tokens.append(self._lexString())
				continue

			if ch == "'":
				tokens.append(self._lexChar())
				continue

			if ch.isdigit():
				tokens.append(self._lexNumber())
				continue

			if ch.isalpha() or ch == "_":
				tokens.append(self._lexWordOrKeywordOrBool())
				continue

			symbol_token = self._lexSymbol()
			if symbol_token:
				tokens.append(symbol_token)
				continue

			raise LexingError(f"Unexpected character '{ch}' at index {self._pos}")

		tokens.append(Token(TokenType.EOF, self._line, self._col, 0))
		return TokenStream(tokens)


	def _peek(self, offset: int = 0) -> str:
		"Peek at the next character."
		idx = self._pos + offset
		if idx >= self._length:
			return ""
		return self._source[idx]


	def _advance(self, steps: int = 1) -> str:
		"Advance the character pointer by some steps."
		ch = self._peek()
		end = min(self._pos + steps, self._length)
		consumed = self._source[self._pos:end]
		self._pos = end
		for char in consumed:
			if char == "\n":
				self._line += 1
				self._col = 1
			else:
				self._col += 1
		return ch


	def _makeToken(self, token_type: TokenType, value, start: int, line: int, col: int) -> Token:
		"Create a token with its source position and consumed source length."
		return Token(token_type, line, col, self._pos - start, value)
	

	def _skipComments(self):
		"Handle single and multi-line comments."

		if self._peek(0) == "/" and self._peek(1) == "/" and self._peek(2) == "/":
			self._advance(3)
			while self._pos < self._length:
				if self._peek(0) == "/" and self._peek(1) == "/" and self._peek(2) == "/":
					self._advance(3)
					break
				self._advance()
		else:
			self._advance(2)
			while self._pos < self._length and self._peek() != "\n":
				self._advance()


	def _lexNumber(self) -> Token:
		"""
		Tokenize a number.
		Can tokenize integars, floating numbers, hexadecimal (0x) and binary (0b)
		"""
		start = self._pos
		line = self._line
		col = self._col

		if self._peek() == "0":
			next_ch = self._peek(1).lower()

			if next_ch == "x":
				self._advance(2)
				while self._pos < self._length and (self._peek().isdigit() or self._peek().lower() in "abcdef"):
					self._advance()
				val = int(self._source[start:self._pos], 16)
				return self._makeToken(TokenType.Hex, val, start, line, col)

			elif next_ch == "b":
				self._advance(2)
				while self._pos < self._length and self._peek() in "01":
					self._advance()
				val = int(self._source[start:self._pos], 2)
				return self._makeToken(TokenType.Bin, val, start, line, col)

		is_float = False

		while self._pos < self._length:
			if self._peek().isdigit():
				self._advance()
			elif self._peek() == "." and not is_float and self._peek(1).isdigit():
				is_float = True
				self._advance()
			else:
				break

		num_str = self._source[start:self._pos]

		if is_float:
			return self._makeToken(TokenType.Float, float(num_str), start, line, col)

		return self._makeToken(TokenType.Int, int(num_str), start, line, col)


	def _lexString(self) -> Token:
		"Tokenize a string and process escape sequences."
		start = self._pos
		line = self._line
		col = self._col
		self._advance()
		chars = []

		while self._pos < self._length:
			ch = self._peek()
			if ch == '"':
				break
			if ch == '\\':
				self._advance() 
				if self._pos >= self._length:
					raise LexingError("Unterminated string literal")
				
				escaped = self._peek()
				if escaped == 'n':
					chars.append('\n')
				elif escaped == 't':
					chars.append('\t')
				elif escaped == 'r':
					chars.append('\r')
				elif escaped == '\\':
					chars.append('\\')
				elif escaped == '"':
					chars.append('"')
				else:
					chars.append(escaped)
				
				self._advance()
				continue

			chars.append(ch)
			self._advance()

		if self._pos >= self._length:
			raise LexingError("Unterminated string literal")

		self._advance()
		return self._makeToken(TokenType.String, "".join(chars), start, line, col)


	def _lexChar(self) -> Token:
		"Tokenize a character literal, handling escape sequences."
		start = self._pos
		line = self._line
		col = self._col
		self._advance()

		if self._pos >= self._length:
			raise LexingError("Unterminated char literal")

		ch = self._peek()
		if ch == '\\':
			self._advance()
			if self._pos >= self._length:
				raise LexingError("Unterminated char literal")

			escaped = self._peek()
			if escaped == 'n':
				val = '\n'
			elif escaped == 't':
				val = '\t'
			elif escaped == 'r':
				val = '\r'
			elif escaped == '\\':
				val = '\\'
			elif escaped == "'":
				val = "'"
			else:
				val = escaped
			self._advance()
		else:
			val = ch
			self._advance()

		if self._pos >= self._length or self._peek() != "'":
			raise LexingError("Unterminated or multi-character char literal")

		self._advance() 
		return self._makeToken(TokenType.Char, val, start, line, col)


	def _lexWordOrKeywordOrBool(self) -> Token:
		"Tokenize an identifier, keyword or boolean value."

		start = self._pos
		line = self._line
		col = self._col
		while self._pos < self._length and (self._peek().isalnum() or self._peek() == "_"):
			self._advance()
		text = self._source[start:self._pos]

		if text == KeywordType.BoolTrue.value:
			return self._makeToken(TokenType.Bool, True, start, line, col)
		if text == KeywordType.BoolFalse.value:
			return self._makeToken(TokenType.Bool, False, start, line, col)
		if text in KEYWORD_MAP:
			return self._makeToken(TokenType.Keyword, KEYWORD_MAP[text], start, line, col)
		return self._makeToken(TokenType.Word, text, start, line, col)


	def _lexSymbol(self) -> Optional[Token]:
		"Tokenize a symbol."
		start = self._pos
		line = self._line
		col = self._col

		if self._pos + 1 < self._length:
			two_char = self._source[self._pos:self._pos + 2]
			if two_char in SYMBOL_MAP:
				self._advance(2)
				return self._makeToken(TokenType.Symbol, SYMBOL_MAP[two_char], start, line, col)

		one_char = self._peek()
		if one_char in SYMBOL_MAP:
			self._advance(1)
			return self._makeToken(TokenType.Symbol, SYMBOL_MAP[one_char], start, line, col)

		return None

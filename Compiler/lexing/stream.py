from Compiler.lexing.defintions import KeywordType, SymbolType
from Compiler.lexing.tokens import Token, TokenType


class TokenStream:
    "Stream for easier manipulation of tokens."


    def __init__(self, tokens: list[Token]) -> None:
        self._tokens = tokens
        self._pos = 0


    def peek(self, offset: int = 0) -> Token:
        "Take a look at the token after some offset. 0 offset for the next token."
        idx = self._pos + offset
        if idx >= len(self._tokens):
            return Token(TokenType.EOF, length=0)
        return self._tokens[idx]


    def advance(self, steps: int = 1) -> Token:
        "Get the token at the next position and advance by some steps."
        tok = self.peek()
        self._pos += steps
        return tok


    def backtrack(self, steps: int = 1):
        "Move the position tracker back."
        self._pos -= steps


    def expectToken(self, type: TokenType) -> Token | None:
        "Expect a certain type of token. Returns none if the token type does not match."
        if self.peek().type == type:
            return self.advance()


    def expectKeyword(self, kw: KeywordType) -> Token | None:
        "Expect a certain keyword token. Returns none if the keyword or the token type does not match."
        if self.peek().type == TokenType.Keyword and self.peek().value == kw:
            return self.advance()


    def expectSymbol(self, sym: SymbolType) -> Token | None:
        "Expect a certain symbol token. Returns none if the symbol or the token type does not match."
        if self.peek().type == TokenType.Symbol and self.peek().value == sym:
            return self.advance()

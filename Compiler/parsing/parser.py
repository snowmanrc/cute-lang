from Compiler.error import ParsingError
from pathlib import Path

from Compiler.lexing.lexer import Lexer
from Compiler.lexing.stream import TokenStream
from Compiler.lexing.tokens import KeywordType, SymbolType, Token, TokenType

from Compiler.parsing.nodes import Node
from Compiler.parsing.rules import Rules



class Parser:


    def __init__(self) -> None:
        self._tokens: TokenStream

        self._stmtexpr_handlers: dict = {
            KeywordType.Let:     self._parseDecl,
            KeywordType.If:      self._parseIf,
            KeywordType.While:   self._parseWhile,
            KeywordType.For:     self._parseFor,
            KeywordType.Return:  self._parseReturn,
            KeywordType.Builtin: self._parseBuiltin,
            SymbolType.LBrace:   self._parseBlock,
        }


    def parse(self, path: Path, tokens: TokenStream) -> Node.Source:
        "Parses a token stream and returns an AST representation of the source code."
        
        self._tokens = tokens
        nodes = []

        while True:
            self._eatStmtEnders()

            if self._tokens.expectKeyword(KeywordType.Func):
                self._tokens.backtrack()
                nodes.append(self._parseFunc())
                continue

            if self._tokens.expectKeyword(KeywordType.Struct):
                self._tokens.backtrack()
                nodes.append(self._parseStruct())
                continue

            if self._tokens.expectKeyword(KeywordType.Namespace):
                self._tokens.backtrack()
                nodes.append(self._parseNamespace())
                continue

            if self._tokens.expectSymbol(SymbolType.At):
                self._tokens.backtrack()
                nodes.append(self._parseCompilerDirective())
                continue

            if self._tokens.peek().type == TokenType.EOF:
                break

            raise ParsingError(f"Unexpected token: {self._tokens.peek()}")

        return Node.Source(path, nodes)


    def _eatStmtEnders(self):
        """Consume trailing newlines or semicolons."""
        
        while self._tokens.peek().type == TokenType.EOL or self._tokens.expectSymbol(SymbolType.Semicolon):
            self._tokens.advance()



    def _parseExpression(self, prev_bp: float = 0) -> Node.Expression:
        """Parse expressions using Pratt parsing (binding powers)."""

        if self._tokens.peek().value in self._stmtexpr_handlers:
            current_token = self._tokens.peek()
            lhs = self._stmtexpr_handlers[current_token.value]()
        else:
            symbol_token = self._tokens.expectToken(TokenType.Symbol)
        
            # Handle prefix / atomic expressions
            if symbol_token is None:
                lhs = self._parseAtom()
            elif symbol_token.value == SymbolType.LParen:
                lhs = self._parseExpression()
                if self._tokens.expectSymbol(SymbolType.RParen) is None:
                    raise ParsingError("Unterminated paran.")
            elif symbol_token.value in Rules.UNARY_OP_MAPPING:
                unary = Rules.UNARY_OP_MAPPING[symbol_token.value]
                l_bp, r_bp = Rules.OPERATOR_BINDING_POWER[unary]
                lhs = self._parseExpression(r_bp)
                lhs = Node.UnaryOp(unary, lhs)
            else:
                raise ParsingError(f"Unexpected token {self._tokens.peek()}")

        # Handle infix / postfix operators
        while True:
            
            if self._tokens.expectToken(TokenType.EOL) or self._tokens.expectToken(TokenType.EOF):
                self._tokens.backtrack()
                return lhs

            if self._tokens.expectSymbol(SymbolType.Semicolon):
                self._tokens.backtrack()
                print(lhs)
                return lhs


            if self._tokens.peek().value in Rules.STATEMENT_ENDERS:
                return lhs

            if self._tokens.expectKeyword(KeywordType.As):
                self._tokens.backtrack()
                if prev_bp >= Rules.TYPECAST_BP:
                    return lhs
                lhs = self._parseTypeCast(lhs)
                continue

            symbol_token = self._tokens.expectToken(TokenType.Symbol)

            if symbol_token is None:
                raise ParsingError("Expected symbol.")

            if symbol_token.value == SymbolType.DoubleColon:
                if not isinstance(lhs, (Node.Identifier, Node.NamespaceAccess)):
                    raise ParsingError("Invalid namespace access.")
                
                atom = self._parseAtom()
                if not isinstance(atom, Node.Identifier):
                    raise ParsingError("Expected indentifier.")

                lhs = Node.NamespaceAccess(lhs, atom)
                continue

            if symbol_token.value == SymbolType.LParen:
                self._tokens.backtrack()
                if prev_bp >= Rules.PARENTHESIS_INFIX_BP:
                    return lhs
                lhs = self._parseCall(lhs)
                continue

            operation = Rules.BINARY_OPERATOR_MAPPING.get(symbol_token.extract(SymbolType))
            if operation is None:
                raise ParsingError(f"Unknown token: {self._tokens.peek()}")

            l_bp, r_bp = Rules.OPERATOR_BINDING_POWER[operation]
            if prev_bp > l_bp:
                self._tokens.backtrack()
                return lhs

            lhs = Node.BinaryOp(operation, lhs, self._parseExpression(r_bp))


    def _parseAtom(self) -> Node.Literal | Node.Identifier:
        """Parse literals and identifiers."""
        
        token = self._tokens.advance()

        if token.type in (TokenType.Int, TokenType.Hex, TokenType.Bin):
            return Node.Literal("int", token.extract(int))
        elif token.type == TokenType.Float:
            return Node.Literal("float", token.extract(float))
        elif token.type == TokenType.Bool:
            return Node.Literal("bool", token.extract(bool))
        elif token.type == TokenType.Char:
            return Node.Literal("char", token.extract(str))
        elif token.type == TokenType.String:
            return Node.Literal("string", token.extract(str))
        elif token.type == TokenType.Word:
            return Node.Identifier(token.extract(str))
        else:
            raise ParsingError(f"Expected atomic expression! Got {token}")


    def _parseCall(self, callee: Node.Expression) -> Node.Call:
        """Parse function call expressions and arguments."""
        
        if self._tokens.expectSymbol(SymbolType.LParen) is None:
            raise ParsingError("Expected Left Paren")

        args = []
        while self._tokens.expectSymbol(SymbolType.RParen) is None:
            args.append(self._parseExpression())
            if not self._tokens.expectSymbol(SymbolType.Comma):
                if self._tokens.expectSymbol(SymbolType.RParen) is None:
                    raise ParsingError("Expected Right Paren")
                break

        return Node.Call(callee, args)


    def _parseTypeCast(self, value: Node.Expression) -> Node.TypeCast:
        """Parse a type cast"""

        if self._tokens.expectKeyword(KeywordType.As) is None:
            raise ParsingError("Expected 'as'")
        
        type_token = self._tokens.expectToken(TokenType.Word)
        if type_token is None:
            raise ParsingError("Expected type after 'as'")

        return Node.TypeCast(value, Node.Identifier(type_token.extract(str)))

    
    def _parseBlock(self) -> Node.Block:
        """Parse a block of statements enclosed in curly braces."""
        
        if self._tokens.expectSymbol(SymbolType.LBrace) is None:
            raise ParsingError("Expected Left Brace")

        stmts = []
        while self._tokens.expectSymbol(SymbolType.RBrace) is None:
            self._eatStmtEnders()
            expr = self._parseExpression()
            stmts.append(expr)
            self._eatStmtEnders()


        # bug
        # let z = { 20; 100; 22 } only puts 20 in the block 
        
        return Node.Block(stmts)


    def _parseDecl(self, *, type_must_be_specified: bool = False, let_required: bool = True, no_value: bool = False) -> Node.Declaration:
        """Parse variable declarations."""
        
        token = self._tokens.expectKeyword(KeywordType.Let)
        if let_required and token is None:
            raise ParsingError("Expected keyword Let")

        name_token = self._tokens.expectToken(TokenType.Word)
        if name_token is None:
            raise ParsingError("Expected identifier name")
        name = name_token.extract(str)

        if self._tokens.expectSymbol(SymbolType.Colon):
            decl_type_token = self._tokens.expectToken(TokenType.Word)
            if decl_type_token is None:
                raise ParsingError("Expected type annotation")
            decl_type = decl_type_token.extract(str)
        else:
            if type_must_be_specified:
                raise ParsingError("Type must be specified for this declaration.")
            decl_type = None

        value = self._parseExpression() if (self._tokens.expectSymbol(SymbolType.Equal) and not no_value) else None

        return Node.Declaration(name, Node.Identifier(decl_type) if decl_type else None, value)


    def _parseIf(self) -> Node.If:
        """Parse conditional if-else statements."""
        
        if self._tokens.expectKeyword(KeywordType.If) is None:
            raise ParsingError("Expected keyword If")

        condition = self._parseExpression()
        then_block = self._parseBlock()
        else_stmt = self._parseExpression() if self._tokens.expectKeyword(KeywordType.Else) is not None else None

        return Node.If(condition, then_block, else_stmt)


    def _parseWhile(self) -> Node.While:
        """Parse while loops."""
        
        if self._tokens.expectKeyword(KeywordType.While) is None:
            raise ParsingError("Expected keyword While")

        condition = self._parseExpression()
        block = self._parseBlock()

        return Node.While(condition, block)


    def _parseFor(self) -> Node.For:
        """Parse for loops."""
        
        if self._tokens.expectKeyword(KeywordType.For) is None:
            raise ParsingError("Expected keyword For")

        init = self._parseExpression()
        if self._tokens.expectSymbol(SymbolType.Comma) is None:
            raise ParsingError("Expected comma after init")

        condition = self._parseExpression()
        if self._tokens.expectSymbol(SymbolType.Comma) is None:
            raise ParsingError("Expected comma after condition")

        step = self._parseExpression()
        block = self._parseBlock()

        return Node.For(init, condition, step, block)


    def _parseReturn(self) -> Node.Return:
        """Parse return statements."""
        
        if self._tokens.expectKeyword(KeywordType.Return) is None:
            raise ParsingError("Expected keyword Return")

        if self._tokens.expectSymbol(SymbolType.Semicolon) or self._tokens.peek().type == TokenType.EOL:
            return Node.Return()

        value = self._parseExpression()
        return Node.Return(value)


    def _parseFunc(self) -> Node.Function:
        """Parse function definitions."""
        
        if self._tokens.expectKeyword(KeywordType.Func) is None:
            raise ParsingError("Expected keyword Func")

        name_token = self._tokens.expectToken(TokenType.Word)
        if name_token is None:
            raise ParsingError("Expected function name")
        name = name_token.extract(str)

        if self._tokens.expectSymbol(SymbolType.LParen) is None:
            raise ParsingError("Expected left parenthesis")

        params = []
        while True:
            if self._tokens.expectSymbol(SymbolType.RParen):
                break
            params.append(self._parseDecl(type_must_be_specified=True, let_required=False))
            self._tokens.expectSymbol(SymbolType.Comma)

        if self._tokens.expectSymbol(SymbolType.Arrow) is None:
            raise ParsingError("Expected return type arrow")

        return_type_token = self._tokens.expectToken(TokenType.Word)
        if return_type_token is None:
            raise ParsingError("Expected return type")
        return_type = return_type_token.extract(str)

        self._eatStmtEnders()
        body = self._parseBlock()

        return Node.Function(name, params, body, Node.Identifier(return_type))


    def _parseBuiltin(self) -> Node.BuiltinCommand:
        """Parse builtin commands."""
        
        if self._tokens.expectKeyword(KeywordType.Builtin) is None:
            raise ParsingError("Expected keyword Builtin")

        args: list[Node.Identifier] = []
        while not (self._tokens.expectSymbol(SymbolType.Semicolon) or self._tokens.expectToken(TokenType.EOL)):
            token = self._tokens.expectToken(TokenType.Word)
            if token is None:
                raise ParsingError("Expected word argument")
            args.append(Node.Identifier(token.extract(str)))

        self._tokens.backtrack() # back to the stmt ender

        return Node.BuiltinCommand(args)


    def _parseStruct(self) -> Node.Struct:
        """Parse Struct struct definitions."""
        
        if self._tokens.expectKeyword(KeywordType.Struct) is None:
            raise ParsingError("Expected keyword Struct")

        name_token = self._tokens.expectToken(TokenType.Word)
        if name_token is None:
            raise ParsingError("Expected Struct name")
        name = name_token.extract(str)

        if self._tokens.expectSymbol(SymbolType.Star):
            return Node.Struct(name, True, [])

        if self._tokens.expectSymbol(SymbolType.LBrace) is None:
            raise ParsingError("Expected left brace")

        fields = []
        while not self._tokens.expectSymbol(SymbolType.RBrace):
            self._eatStmtEnders()
            fields.append(self._parseDecl(type_must_be_specified=True, let_required=False, no_value=True))

            if self._tokens.expectSymbol(SymbolType.Comma):
                continue

            self._eatStmtEnders()
            if self._tokens.expectSymbol(SymbolType.RBrace):
                break

        return Node.Struct(name, False, fields)


    def _parseNamespace(self) -> Node.Namespace:
        """Parse a namespace containing top-level artifacts."""

        if self._tokens.expectKeyword(KeywordType.Namespace) is None:
            raise ParsingError("Expected keyword Namespace")

        name_token = self._tokens.expectToken(TokenType.Word)
        if name_token is None:
            raise ParsingError("Expected namespace name")
        name = name_token.extract(str)

        if self._tokens.expectSymbol(SymbolType.LBrace) is None:
            raise ParsingError("Expected left brace after namespace name")

        artifacts: list[Node.Artifact] = []

        while True:
            self._eatStmtEnders()

            if self._tokens.expectSymbol(SymbolType.RBrace):
                break
            if self._tokens.peek().type == TokenType.EOF:
                raise ParsingError(f"Unterminated namespace {name}")

            if self._tokens.expectKeyword(KeywordType.Func):
                self._tokens.backtrack()
                artifacts.append(self._parseFunc())
            elif self._tokens.expectKeyword(KeywordType.Struct):
                self._tokens.backtrack()
                artifacts.append(self._parseStruct())
            elif self._tokens.expectKeyword(KeywordType.Namespace):
                self._tokens.backtrack()
                artifacts.append(self._parseNamespace())
            elif self._tokens.expectSymbol(SymbolType.At):
                self._tokens.backtrack()
                artifacts.append(self._parseCompilerDirective())
            else:
                raise ParsingError(f"Unexpected token in namespace {name}: {self._tokens.peek()}")

        return Node.Namespace(name, artifacts)


    def _parseCompilerDirective(self) -> Node.CompilerDirective:

        if self._tokens.expectSymbol(SymbolType.At) is None:
            raise ParsingError("Expected @")

        name_token = self._tokens.expectToken(TokenType.Word)
        if name_token is None:
            raise ParsingError("Expected directive name")
        name = name_token.extract(str)

        args: list[Node.Identifier | Node.Literal] = []
        while not (self._tokens.expectSymbol(SymbolType.Semicolon) or self._tokens.expectToken(TokenType.EOL)):
            try:
                token = self._parseAtom()
            except ValueError:
                break
            
            args.append(token)

        return Node.CompilerDirective(name, args)

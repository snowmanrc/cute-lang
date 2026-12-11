from Compiler.lexing.lexer import Lexer
from Compiler.parsing.parser import Parser
from Compiler.parsing.nodes import Node

from pathlib import Path

class Loader:
    """
    Loads the entire source code.
    Tokenizes and parses the entire source file and all of the source file it includes recursively
    and returns a single 'entity'
    """


    def __init__(self) -> None:
        self._lexer = Lexer()
        self._parser = Parser()
        self._scanned_files: set[str] = set()
        self._root_path: Path = Path()


    def _marked_scanned(self, path: Path):
        self._scanned_files.add(str(path))


    def _is_scanned(self, path: Path):
        return str(path) in self._scanned_files


    def _resolve_path(self, path: Path) -> Path:

        # the order for the file checking would be
        # 1. the directory of the file thats calling the load
        # 2. the directory of the root file
        # 3. system directories (laterrr)

        # todooo
        pass
        return Path()


    def _handle_load_directive(self, directive: Node.CompilerDirective) -> Path:
        if len(directive.args) != 1:
            raise ValueError("Invalid load directive")
        
        if not isinstance(directive.args[0], Node.Literal):
            raise ValueError("Invalid load directive")

        if directive.args[0].type != "string":
            raise ValueError("Invalid load directive")
        
        filepath = str(directive.args[0].value)

        return Path(filepath)


    def _load(self, filepath: Path) -> Node.Program:

        if not filepath.exists():
            raise FileNotFoundError(f"Could not be loaded: {filepath}")
        
        with open(filepath) as file:
            content = file.read()

        stream = self._lexer.tokenize(content)
        program = self._parser.parse(stream)

        sub_programs: list[Node.Program] = []

        for artif in program.artifacts:

            if not isinstance(artif, Node.CompilerDirective): continue
            if artif.name != "load": continue

            file_to_load = self._handle_load_directive(artif)
            path_to_load = Path(file_to_load).resolve().absolute()

            if str(path_to_load) in self._scanned_files:
                continue

            sub_program = self._load(path_to_load)
            sub_programs.append(sub_program)

        # todoo: this program combination bit can be better

        artifacts = []
        for p in sub_programs:
            artifacts.extend(p.artifacts)

        artifacts.extend(program.artifacts)
        program.artifacts = artifacts

        self._scanned_files.add(str(filepath))

        return program


    def load(self, filepath: str) -> Node.Program:
        "Loads the program tree from a file. Will recursively load every file of the source."

        path = Path(filepath).absolute()
        self._root_path = path.parent

        return self._load(path)
        
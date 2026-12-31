from Compiler.error import LoadingError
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
        self._sources: dict[str, Node.Source] = {}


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
        
        if path.parent == Path("cute"):
            path = Path("Lib") / path

        path = path.parent / (path.name + ".ct")

        return path.absolute()


    def _handle_load_directive(self, directive: Node.CompilerDirective) -> tuple[Path, str]:
        if len(directive.args) == 0:
            raise LoadingError("Invalid load directive")
        
        if not isinstance(directive.args[0], Node.Literal):
            raise LoadingError("Invalid load directive")

        if directive.args[0].type != "string":
            raise LoadingError("Invalid load directive")

        filepath = str(directive.args[0].value)

        if len(directive.args) > 1:
            if not isinstance(directive.args[1], Node.Identifier) and directive.args[1].value != "as":
                raise LoadingError("Invalid load directive") 

            if len(directive.args) <= 2:
                raise LoadingError("Invalid load directive") 

            if not isinstance(directive.args[2], Node.Identifier):
                raise LoadingError("Invalid load directive") 

            return (Path(filepath), str(directive.args[2].value))
        

        return (Path(filepath), "")


    def _iter_artifacts(self, artifacts: list[Node.Artifact]):
        for artifact in artifacts:
            yield artifact
            if isinstance(artifact, Node.Namespace):
                yield from self._iter_artifacts(artifact.artifacts)


    def _load(self, filepath: Path) -> Node.Source:

        if not filepath.exists():
            raise LoadingError(f"Could not be loaded: {filepath}")

        if str(filepath) in self._sources:
            return self._sources[str(filepath)]
        
        with open(filepath) as file:
            content = file.read()

        stream = self._lexer.tokenize(content)
        source = self._parser.parse(filepath, stream)
        self._sources[str(filepath)] = source

        loaded_sources: list[Node.Source] = []

        for artif in self._iter_artifacts(source.artifacts):
            if not isinstance(artif, Node.CompilerDirective): continue
            if artif.name != "load": continue
            path_to_load, namespace = self._handle_load_directive(artif)
            path_to_load = self._resolve_path(path_to_load)
            src = self._load(path_to_load)

            if len(namespace) == 0:
                loaded_sources.append(src)
            else:
                ns = Node.Namespace(namespace, [], src.symtable) # linking the sym table!
                source.artifacts.append(ns)

        source.loaded_sources = loaded_sources

        return source


    def load(self, filepath: str) -> Node.Program:
        "Loads the program tree from a file. Will recursively load every file of the source."

        path = Path(filepath).absolute()
        self._root_path = path.parent

        root_src = self._load(path)

        return Node.Program(self._sources, root_src)

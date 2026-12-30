import sys

from Compiler.error import (
	CodeGenError,
	CheckingError,
	ImageError,
	LexingError,
	LoadingError,
	ParsingError,
	ResolutionError,
)
from Compiler.loading.loader import Loader
from Compiler.resolution.resolver import Resolver
from Compiler.checking.checker import TypeChecker
from Compiler.codegen.generator import CodeGenerator


class Orchestrator:
	"""
	Orchestrates the compilation process.
	"""

	def __init__(self) -> None:
		pass


	def getDefaultOutpath(self, srcfile: str) -> str:
		"Get the default outfile of the compiled source file."
		return srcfile.removesuffix(".ct") + ".cute"


	def compile(self, srcfile: str, outfile: str):
		"""
		Compiles a source file into a cute file
		"""

		try:
			loader = Loader()
			program = loader.load(srcfile)
			
			resolver = Resolver()
			resolver.resolve(program)
				
			checker = TypeChecker()
			checker.check(program)

			gen = CodeGenerator()
			gen.generate(program, outfile)
		except (
			LexingError,
			ParsingError,
			ResolutionError,
			CheckingError,
			CodeGenError,
			ImageError,
			LoadingError,
		) as error:
			print(f"{error.__class__.__name__} :: {error}")
			raise error
			


	def run(self):
		"Run the orchestrator."
		
		if len(sys.argv) <= 1 or len(sys.argv) > 3:
			print("usage: cute [filepath] (outpath)")
			exit(2)
		elif len(sys.argv) == 2:
			filepath = sys.argv[1]
			outpath = self.getDefaultOutpath(filepath)
		else:
			filepath = sys.argv[1]
			outpath = sys.argv[2]

		self.compile(filepath, outpath)
		
			

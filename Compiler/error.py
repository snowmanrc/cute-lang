class CompilerError(Exception):
	"""Base class for errors reported by compiler phases."""


class LexingError(CompilerError):
	pass


class ParsingError(CompilerError):
	pass


class ResolutionError(CompilerError):
	pass


class CheckingError(CompilerError):
	pass


class CodeGenError(CompilerError):
	pass


class ImageError(CompilerError):
	pass


class LoadingError(CompilerError):
	pass

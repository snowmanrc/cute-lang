from Compiler.resolution.symbols import Struct

# the entry point of the program
ENTRYPOINT_FUNC_NAME = "main"


# The core builtin types

# used to represent a 'no-type' value
UNK_STRUCT   = Struct("unknown", True)

# used to represent no value return state
NONE_STRUCT  = Struct("none", True)

# primitives
INT_STRUCT   = Struct("int", True)
UINT_STRUCT  = Struct("uint", True)
FLOAT_STRUCT = Struct("float", True)
BOOL_STRUCT  = Struct("bool", True)
CHAR_STRUCT  = Struct("char", True)

# object root type
OBJ_STRUCT   = Struct("object", True)

# data blobl ref type for literals
DBR_STRUCT    = Struct("datablobref", True)

BUILTIN_TYPES = [UNK_STRUCT, NONE_STRUCT, INT_STRUCT, UINT_STRUCT, FLOAT_STRUCT, BOOL_STRUCT, CHAR_STRUCT, OBJ_STRUCT, DBR_STRUCT]
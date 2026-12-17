from Compiler.resolution.symbols import Struct

UNK_STRUCT   = Struct("unknown", True)
NONE_STRUCT  = Struct("none", True)
INT_STRUCT   = Struct("int", True)
UINT_STRUCT  = Struct("uint", True)
FLOAT_STRUCT = Struct("float", True)
BOOL_STRUCT  = Struct("bool", True)
CHAR_STRUCT  = Struct("char", True)
OBJ_STRUCT   = Struct("object", True)
DBR_STRUCT    = Struct("datablobref", True)

PRIMTIVES = [UNK_STRUCT, NONE_STRUCT, INT_STRUCT, UINT_STRUCT, FLOAT_STRUCT, BOOL_STRUCT, CHAR_STRUCT, OBJ_STRUCT, DBR_STRUCT]

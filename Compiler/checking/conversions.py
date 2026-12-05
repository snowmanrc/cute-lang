from enum import Enum, auto

from Compiler.resolution.symbols import Struct
from Compiler.resolution.primitives import *

class CastKind(Enum):
    NoOp    = auto()
    BitCast = auto()
    I2U     = auto()
    U2I     = auto()
    I2F     = auto()
    F2I     = auto()
    U2F     = auto()
    F2U     = auto()


CAST_MAPPING = {

    # (from, to): how to convert

    # int
    (INT_STRUCT,   UINT_STRUCT):  CastKind.BitCast,
    (INT_STRUCT,   FLOAT_STRUCT): CastKind.I2F,
    # (INT_STRUCT,   BOOL_STRUCT):  CastKind.I2B,
    (INT_STRUCT,   CHAR_STRUCT):  CastKind.BitCast,

    # uint
    (UINT_STRUCT,  INT_STRUCT):   CastKind.BitCast,
    (UINT_STRUCT,  FLOAT_STRUCT): CastKind.U2F,
    # (UINT_STRUCT,  BOOL_STRUCT):  CastKind.I2B,
    (UINT_STRUCT,  CHAR_STRUCT):  CastKind.NoOp,

    # float
    (FLOAT_STRUCT, INT_STRUCT):   CastKind.F2I,
    (FLOAT_STRUCT, UINT_STRUCT):  CastKind.F2U,
    # (FLOAT_STRUCT, BOOL_STRUCT):  CastKind.F2B,

    # bool
    (BOOL_STRUCT,  INT_STRUCT):   CastKind.BitCast,
    (BOOL_STRUCT,  UINT_STRUCT):  CastKind.NoOp,
    (BOOL_STRUCT,  FLOAT_STRUCT): CastKind.U2F,

    # char
    (CHAR_STRUCT,  INT_STRUCT):   CastKind.BitCast,
    (CHAR_STRUCT,  UINT_STRUCT):  CastKind.NoOp,

    # object
    (OBJ_STRUCT,   UINT_STRUCT):  CastKind.BitCast,
}


def classify_conversion(src: Struct, dest: Struct) -> CastKind | None:

    if src is NONE_STRUCT or dest is NONE_STRUCT:
        return None

    if src is dest:
        return CastKind.NoOp
    
    if src is UNK_STRUCT or dest is UNK_STRUCT:
        return CastKind.BitCast

    return CAST_MAPPING.get((src, dest))
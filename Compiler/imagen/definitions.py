from enum import Enum

MAGIC_ID = 0x63757465 # spells out cute
HEADER_FORMAT = "<7I"

class Format(Enum):
	i8 = "<b"
	u8 = "<B"
	i16 = "<h"
	u16 = "<H"
	i32 = "<i"
	u32 = "<I"
	f32 = "<f"
	i64 = "<q"
	u64 = "<Q"
	f64 = "<d"
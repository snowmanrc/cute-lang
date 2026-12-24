#ifndef CUTE_OBJECT_H
#define CUTE_OBJECT_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"
#include "utils/utils.h"


struct CtObject;
typedef struct CtObject CtObject;


typedef enum {
	CtObjectKind_Slots   = 0x0,
	CtObjectKind_Bytes   = 0x1,
	CtObjectKind_Special = 0x2
} CtObjectKind;

/*

Slots Object:
- Stores slots along with a type bitmap
- Is the only object to be internally scanned by the GC.

Bytes Object:
- Stores raw bytes.
- Will not be internally scanned by the gc
- Byte data is inlined and can not regrow

Special Object:
- Stores handles among other internal engine things like files, sockets etc
- Will not be internally scanned by the gc
- Requires a destructor

*/


struct CtObject {
	const uint16_t          kind; // affects how the object is allocated.
	uint16_t                gcflag; 
}; 


struct CtSlotsObject {
	CtObject        object; // header
	const uint32_t  count; // the number of slots
	const uint32_t  bitmaplen; // the bitmap is is an array of uint16, this gives the length of that array.
	// remaining data is inlined
};
typedef struct CtSlotsObject CtSlotsObject;


struct CtBytesObject { 
	CtObject        object; // header
	const uint32_t  length; // the total number of bytes that this object can store
	uint32_t        limit; /* the length of usable bytes, can be modified at runtime but remain less than cap.
	Note that this only tells the internals about how many bytes to use. get/set operations still use cap. */
	// remaining data is inlined
};

typedef struct CtBytesObject CtBytesObject;


struct CtSpecialObject { 
};
typedef struct CtSpecialObject CtSpecialObject;



#endif // CUTE_OBJECT_H
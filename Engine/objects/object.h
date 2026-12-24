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
	uint16_t                kind; // affects how the object is allocated.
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
	const uint32_t  cap; // the total number of bytes that this object can store
	uint32_t        len; // the length of usable bytes, can be modified at runtime but remain less than cap.
	// remaining data is inlined
};
typedef struct CtBytesObject CtBytesObject;


struct CtSpecialObject { 
};
typedef struct CtSpecialObject CtSpecialObject;


// // Get a byte at a specific index
// uint8_t
// ct_obj_get_byte(CtObject* obj, uint32_t index);

// // Set a byte at a specific index. Removes the object tag if there was an object there.
// void
// ct_obj_set_byte(CtObject* obj, uint32_t index, uint8_t byte);

// // Load an object with specific data starting from offset. Will FAIL if object is not large enough.
// // Sets all affected type slots to primitive
// void
// ct_obj_load_data(CtObject* obj, uint32_t offset, const uint8_t* data, uint32_t count);


#endif // CUTE_OBJECT_H
#ifndef CUTE_OBJECT_H
#define CUTE_OBJECT_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"


struct CtObject;
typedef struct CtObject CtObject;


struct CtObject {
	const uint32_t          size;
	uint16_t                flag;
	int16_t                 refcount;
}; 

// Get the atoms array from an object pointer
static inline CtAtom*
ct_obj_atoms(CtObject* obj) {
	return (CtAtom*) ((uint8_t*)obj + sizeof(CtObject));
}

// Get the types array from an object pointer
static inline CtAtomTypeSize*
ct_obj_types(CtObject* obj) {
	return (CtAtomTypeSize*) ((uint8_t*)obj + sizeof(CtObject) + sizeof(CtAtom) * obj->size);
}

// Get an atom at a specific index
CtTypedAtom
ct_obj_get(CtObject* obj, uint32_t index);

// Set an atom at a specific index
void
ct_obj_set(CtObject* obj, uint32_t index, CtTypedAtom atom);

// Get a byte at a specific index
uint8_t
ct_obj_get_byte(CtObject* obj, uint32_t index);

// Set a byte at a specific index. Removes the object tag if there was an object there.
void
ct_obj_set_byte(CtObject* obj, uint32_t index, uint8_t byte);



#endif // CUTE_OBJECT_H
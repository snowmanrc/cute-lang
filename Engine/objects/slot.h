#ifndef CUTE_OBJECT_SLOTS_H
#define CUTE_OBJECT_SLOTS_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "utils/utils.h"

#include "objects/object.h"


/*

Methods for the slot object.

ct_so_*

*/

#define CT_SO_BITMASK_SIZE(N) (((N) + 7) / 8)


// Get the atoms array from an object pointer. 
static inline CtAtom*
ct_so_atoms(CtSlotsObject* obj) {
	return (CtAtom*) ((uint8_t*)obj + sizeof(CtSlotsObject));
}


// Get the types bitmap from an object pointer. The size of this is array is given by ct_so_BITMASK_SIZE(N)
static inline uint8_t*
ct_so_types(CtSlotsObject* obj) {
	return (uint8_t*) ((uint8_t*)obj + sizeof(CtSlotsObject) + sizeof(CtAtom) * obj->count);
}


// Get the type at a specific index. Will assert whether the index is within the size of the object.
static inline CtAtomTypeSize
ct_so_get_type(CtSlotsObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->count, "can't get type at specific index, out of bounds wrt object size");
	return ct_utils_is_bit_set(ct_so_types(obj), obj->bitmaplen, i);
	// CT_ATOM_OBJECT is 0x01 so just returning the bool also works
}


// Set the type to primitive at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_so_set_primtype(CtSlotsObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->count, "can't get type at specific index, out of bounds wrt object size");
	ct_utils_clear_bit(ct_so_types(obj), obj->bitmaplen, i);
}


// Set the type to object at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_so_set_objtype(CtSlotsObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->count, "can't get type at specific index, out of bounds wrt object size");
	ct_utils_set_bit(ct_so_types(obj), obj->bitmaplen, i);
}


// Set the type at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_so_set_type(CtSlotsObject* obj, uint32_t i, CtAtomTypeSize t) {
	// todoo: i think this can be done with a mask as well. tho the conditional is barely affecting perf
	if (t == CT_ATOM_OBJECT) ct_so_set_objtype(obj, i); else ct_so_set_primtype(obj, i);
}


// Get an atom at a specific index
CtTypedAtom
ct_so_get(CtSlotsObject* obj, uint32_t index);


// Set an atom at a specific index
void
ct_so_set(CtSlotsObject* obj, uint32_t index, CtTypedAtom atom);



#endif // CUTE_OBJECT_SLOTS_H
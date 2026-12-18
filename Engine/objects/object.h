#ifndef CUTE_OBJECT_H
#define CUTE_OBJECT_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"
#include "utils/utils.h"


#define CT_OBJ_BITMASK_SIZE(N) (((N) + 7) / 8)


struct CtObject;
typedef struct CtObject CtObject;


struct CtObject {
	const uint32_t          size;
	uint16_t                flag;
}; 

// Get the atoms array from an object pointer
static inline CtAtom*
ct_obj_atoms(CtObject* obj) {
	return (CtAtom*) ((uint8_t*)obj + sizeof(CtObject));
}

// Get the types bitmap from an object pointer. The size of this is array is given by CT_OBJ_BITMASK_SIZE(N)
static inline uint8_t*
ct_obj_types(CtObject* obj) {
	return (uint8_t*) ((uint8_t*)obj + sizeof(CtObject) + sizeof(CtAtom) * obj->size);
}

// Get the type at a specific index. Will assert whether the index is within the size of the object.
static inline CtAtomTypeSize
ct_obj_get_type(CtObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->size, "can't get type at specific index, out of bounds wrt object size");
	return ct_utils_is_bit_set(ct_obj_types(obj), CT_OBJ_BITMASK_SIZE(obj->size), i);
	// CT_ATOM_OBJECT is 0x01 so just returning the bool also works
}

// Set the type to primitive at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_obj_set_primtype(CtObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->size, "can't get type at specific index, out of bounds wrt object size");
	ct_utils_clear_bit(ct_obj_types(obj), CT_OBJ_BITMASK_SIZE(obj->size), i);
}


// Set the type to object at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_obj_set_objtype(CtObject* obj, uint32_t i) {
	CT_ASSERT(i < obj->size, "can't get type at specific index, out of bounds wrt object size");
	ct_utils_set_bit(ct_obj_types(obj), CT_OBJ_BITMASK_SIZE(obj->size), i);
}


// Set the type at a specific index. Will assert whether the index is within the size of the object.
static inline void
ct_obj_set_type(CtObject* obj, uint32_t i, CtAtomTypeSize t) {
	if (t == CT_ATOM_OBJECT) ct_obj_set_objtype(obj, i);
	else ct_obj_set_primtype(obj, i);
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

// Load an object with specific data starting from offset. Will FAIL if object is not large enough.
// Sets all affected type slots to primitive
void
ct_obj_load_data(CtObject* obj, uint32_t offset, const uint8_t* data, uint32_t count);


#endif // CUTE_OBJECT_H
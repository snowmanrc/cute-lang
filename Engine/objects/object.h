#ifndef CUTE_OBJECT_H
#define CUTE_OBJECT_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"


struct CtObject;
typedef struct CtObject CtObject;

struct CtObjectManager;
typedef struct CtObjectManager CtObjectManager;


struct CtObject {
	const uint32_t          size;
	uint16_t                flag;
	uint16_t                subobjmask;
}; 


struct CtObjectManager {
	CtObject**              objects_store;
	uint32_t                store_size;
	uint32_t                store_cap;
};


// Startup the object manager.
void
ct_obj_init_mgr(CtObjectManager* mgr);

// End the Object manager and all its resources.
void
ct_obj_end_mgr(CtObjectManager* mgr);

// Allocate a new object.
CtObject*
ct_obj_create(CtObjectManager* mgr, uint32_t size);

// Delete an object.
void
ct_obj_delete(CtObjectManager* mgr, CtObject* obj);

// Get an atom in the container.
CtTypedAtom
ct_obj_get(CtObjectManager* manager, CtObject* obj, uint32_t index);

// Set an atom in the container.
void
ct_obj_set(CtObjectManager* manager, CtObject* obj, uint32_t index, CtTypedAtom atom);

// Get a byte in the container.
uint8_t
ct_obj_get_byte(CtObjectManager* manager, CtObject* obj, uint32_t index);

// Set a byte in the container.
void
ct_obj_set_byte(CtObjectManager* manager, CtObject* obj, uint32_t index, uint8_t byte);

// Create a shallow copy of an object
CtObject*
ct_obj_copy(CtObjectManager* manager, CtObject* obj);


// Increase the refcount of the object.
static inline void
ct_obj_inc_ref(CtObjectManager* mgr, CtObject* obj) {
	obj->subobjmask++;
	// CT_LOG("objects", "Object (%u.%u) [%p] referenced. References: %u\n", obj->bucket->id, obj->id, obj, obj->subobjmask);
}

// Decrease the ref count of an object. Returns true if the object is deleted.
static inline bool
ct_obj_dec_ref(CtObjectManager* mgr, CtObject* obj) {
	obj->subobjmask--;
	// CT_LOG("objects", "Object (%u.%u) [%p] dereferenced. References: %u\n", obj->bucket->id, obj->id, obj, obj->subobjmask);
	if (obj->subobjmask == 0) {
		ct_obj_delete(mgr, obj);
		return true;
	}
	return false;
}

#endif // CUTE_OBJECT_H
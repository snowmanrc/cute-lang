
#include <stdint.h>
#include <string.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "objects/object.h"
#include "objects/manager.h"


// Push an object pointer
static inline void
_ct_obj_push_object(CtObjectManager* mgr, CtObject* obj) {
	if (mgr->store_size >= mgr->store_cap) {
		mgr->objects_store = realloc(mgr->objects_store, sizeof(CtObject*) * mgr->store_cap * 2);
		mgr->store_cap *= 2;
	}
	mgr->objects_store[mgr->store_size++] = obj;
}

void
ct_objmgr_init(CtObjectManager* mgr) {
	mgr->objects_store = malloc(sizeof(CtObject*) * 16);
	mgr->store_size = 0;
	mgr->store_cap = 16;
	CT_LOG("objects", "Initialized object manager.\n");
}


void
ct_objmgr_end(CtObjectManager* mgr) {
	if (mgr->objects_store != NULL) {
		free(mgr->objects_store);
	}
}


CtObject*
ct_objmgr_create(CtObjectManager* mgr, uint32_t size) {

	uint64_t size_in_bytes = sizeof(CtObject) + sizeof(CtAtom) * size + CT_OBJ_BITMASK_SIZE(size);
	CtObject* obj = (CtObject*) malloc(size_in_bytes);

	CtObject header = (CtObject) {
		.size = size,
		.flag = 0,
		.refcount = 0,
	};

	memcpy(obj, &header, sizeof(header));
	memset(ct_obj_atoms(obj), 0, sizeof(CtAtom) * size);
	memset(ct_obj_types(obj), 0, CT_OBJ_BITMASK_SIZE(size));

	_ct_obj_push_object(mgr, obj);

	CT_LOG("objects", "Object [%p] allocated. size = %u atoms. sb = %u bytes.\n", obj, obj->size, size_in_bytes);

	return obj;
}


void
ct_objmgr_delete(CtObjectManager* mgr, CtObject* obj) {

	unsigned int j = 0;
	while (j < mgr->store_size) {
		if (mgr->objects_store[j] == obj) break;
		j++;
	}
	
	free(obj);
	
	while (j + 1 < mgr->store_size) {
		mgr->objects_store[j] = mgr->objects_store[j + 1];
		j++;
	}

	mgr->store_size--;

	CT_LOG("objects", "Object [%p] unallocated.\n", obj);
}


CtObject*
ct_objmgr_copy(CtObjectManager* manager, CtObject* obj) {
	CtObject* copy = ct_objmgr_create(manager, obj->size);
	memcpy(ct_obj_atoms(copy), ct_obj_atoms(obj), obj->size * sizeof(CtAtom));
	memcpy(ct_obj_types(copy), ct_obj_types(obj),CT_OBJ_BITMASK_SIZE(obj->size));
	CT_LOG("objects", "Object [%p] copied from Object [%p]\n", copy, obj);
	return copy;
}
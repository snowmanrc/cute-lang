#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "core/context.h"
#include "objects/object.h"
#include "utils/utils.h"


static inline CtAtom*
_ct_obj_data(CtObject* obj) {
	return (CtAtom*) ((uint8_t*)obj + sizeof(CtObject));
}

static inline CtAtomTypeSize*
_ct_obj_type(CtObject* obj) {
	return (CtAtomTypeSize*) ((uint8_t*)obj + sizeof(CtObject) + sizeof(CtAtom) * obj->size);
}


// Push an object pointer
static inline void
_ct_obj_push_object(CtObjectManager* mgr, CtObject* obj) {
	if (mgr->store_size >= mgr->store_cap) {
		printf("new cap: %u\n", mgr->store_cap * 2);
		mgr->objects_store = realloc(mgr->objects_store, sizeof(CtObject*) * mgr->store_cap * 2);
		mgr->store_cap *= 2;
	}
	mgr->objects_store[mgr->store_size++] = obj;
}


void
ct_obj_init_mgr(CtObjectManager* mgr) {
	mgr->objects_store = malloc(sizeof(CtObject*) * 16);
	mgr->store_size = 0;
	mgr->store_cap = 16;
	CT_LOG("objects", "Initialized object manager.\n");
}

// End the Object manager and all its resources.
void
ct_obj_end_mgr(CtObjectManager* mgr) {
	if (mgr->objects_store != NULL) {
		free(mgr->objects_store);
	}
}

// Allocate a new object.
CtObject*
ct_obj_create(CtObjectManager* mgr, uint32_t size) {

	CtObject* obj = (CtObject*) malloc(sizeof(CtObject) + sizeof(CtAtom) * size + sizeof(CtAtomTypeSize) * size);

	CtObject header = (CtObject) {
		.size = size,
		.flag = 0,
		.subobjmask = 0,
	};

	memcpy(obj, &header, sizeof(header));
	memset(_ct_obj_data(obj), 0, sizeof(CtAtom) * size);
	memset(_ct_obj_type(obj), 0, sizeof(CtAtomTypeSize) * size);

	_ct_obj_push_object(mgr, obj);

	for (int i = 0; i < mgr->store_size; i++) {
		printf("%p : ", mgr->objects_store[i]);
	}
	printf("\n");

	CT_LOG("objects", "Object [%p] allocated. size = %u atoms.\n", obj, obj->size);

	return obj;
}


void
ct_obj_delete(CtObjectManager* mgr, CtObject* obj) {

	int j = 0;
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

// Get an atom in the container.
CtTypedAtom
ct_obj_get(CtObjectManager* manager, CtObject* obj, uint32_t index) {

	if (index >= obj->size) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return (CtTypedAtom){CT_ATOM_PRIMITIVE, (CtAtom){0}};
	}

	return (CtTypedAtom){_ct_obj_type(obj)[index], _ct_obj_data(obj)[index]};
}

// Set an atom in the container.
void
ct_obj_set(CtObjectManager* manager, CtObject* obj, uint32_t index, CtTypedAtom atom) {

	if (index >= obj->size) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return;
	}

	if (_ct_obj_type(obj) == CT_ATOM_PRIMITIVE && atom.type == CT_ATOM_OBJECT) {
		obj->subobjmask++; // todoo: replace with bit set
	}

	_ct_obj_data(obj)[index] = atom.atom;
	_ct_obj_type(obj)[index] = atom.type;
}

// Get a byte in the container.
uint8_t
ct_obj_get_byte(CtObjectManager* manager, CtObject* obj, uint32_t index) {

	if (index >= obj->size * sizeof(CtAtom)) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return 0;
	}

	return ((uint8_t*)_ct_obj_data(obj))[index];
}

// Set a byte in the container.
void
ct_obj_set_byte(CtObjectManager* manager, CtObject* obj, uint32_t index, uint8_t byte) {
	
	if (index >= obj->size * sizeof(CtAtom)) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return;
	}

	((uint8_t*)_ct_obj_data(obj))[index] = byte;
	_ct_obj_type(obj)[index/sizeof(CtAtom)] = CT_ATOM_PRIMITIVE;
	// object might be overwritten here
}

// Create a shallow copy of an object
CtObject*
ct_obj_copy(CtObjectManager* manager, CtObject* obj) {
	CtObject* copy = ct_obj_create(manager, obj->size);
	memcpy(_ct_obj_data(copy), _ct_obj_data(obj), obj->size * sizeof(CtAtom));
	memcpy(_ct_obj_type(copy), _ct_obj_type(obj), obj->size * sizeof(CtAtomTypeSize));
	// CT_LOG("objects", "Object (%u.%u) copied from Object (%u.%u)\n", copy->bucket->id, copy->id, obj->bucket->id, obj->id);
	return copy;
}

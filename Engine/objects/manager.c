
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "core/context.h"
#include "objects/bytes.h"
#include "objects/object.h"
#include "objects/slot.h"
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

void
ct_objmgr_add_context(CtObjectManager* mgr, CtContext* ctx) {
	mgr->ctx = ctx;
};


CtSlotsObject*
ct_objmgr_create_so(CtObjectManager* mgr, uint32_t slot_count) {

	uint64_t size_in_bytes = sizeof(CtSlotsObject) + sizeof(CtAtom) * slot_count + CT_SO_BITMASK_SIZE(slot_count);
	CtSlotsObject* obj = (CtSlotsObject*) malloc(size_in_bytes);

	memcpy(
		obj, 
		&(CtSlotsObject) {.object = {CtObjectKind_Slots, false,}, .count = slot_count, .bitmaplen = CT_SO_BITMASK_SIZE(slot_count)},
		sizeof(CtSlotsObject)
	);

	memset(ct_so_atoms(obj), 0, obj->count);
	memset(ct_so_types(obj), 0, obj->bitmaplen);

	_ct_obj_push_object(mgr, (CtObject*) obj);

	CT_LOG("objects", "Slot Object [%p] allocated. count = %u atoms. sb = %lu bytes.\n", obj, obj->count, size_in_bytes);

	if (mgr->store_size > CT_CONF_MAX_OBJECTS_THRESHOLD) {
		ct_objmgr_collect(mgr);
	}
	
	return obj;
}


CtBytesObject*
ct_objmgr_create_bo(CtObjectManager* mgr, uint32_t len) {

	uint32_t size_in_bytes = sizeof(CtBytesObject) + len;
	CtBytesObject* obj = (CtBytesObject*) malloc(size_in_bytes);

	memcpy(
		obj, 
		&(CtBytesObject) {.object = {CtObjectKind_Bytes, false,}, .length = len, .limit = len},
		sizeof(CtSlotsObject)
	);

	memset(ct_bo_data(obj), 0, obj->length);

	CT_LOG("objects", "Slot Object [%p] allocated. length = %u bytes sb = %lu bytes.\n", obj, obj->length, size_in_bytes);

	if (mgr->store_size > CT_CONF_MAX_OBJECTS_THRESHOLD) {
		ct_objmgr_collect(mgr);
	}
	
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


// CtObject*
// ct_objmgr_copy(CtObjectManager* manager, CtObject* obj) {
// 	CtObject* copy = ct_objmgr_create(manager, obj->size);
// 	memcpy(ct_obj_atoms(copy), ct_obj_atoms(obj), obj->size * sizeof(CtAtom));
// 	memcpy(ct_obj_types(copy), ct_obj_types(obj),CT_OBJ_BITMASK_SIZE(obj->size));
// 	CT_LOG("objects", "Object [%p] copied from Object [%p]\n", copy, obj);
// 	return copy;
// }


static inline void
_ct_objmgr_scan_so(CtSlotsObject* obj) {
	for (uint32_t i = 0; i < obj->count; i++) {
		if (ct_so_get_type(obj, i) == CT_ATOM_OBJECT) {
			CtObject* o = ct_so_atoms(obj)[i].as_object;
			if (o->kind == CtObjectKind_Slots) _ct_objmgr_scan_so((CtSlotsObject*) o);
		}
	}
}


void
ct_objmgr_collect(CtObjectManager* mgr) {

	// tho, if store size is 0, this should not be called
	// did not insert an assert here because its pretty recoverable
	// writing a log just in case
	if (mgr->store_size == 0) {
		CT_LOG("objects", "Skipped garbage collection because object store was empty. unexpected.\n");
		return;
	};

	CT_LOG("objects", "Starting garbage collection.\n");

	CtCallStack* cs = &mgr->ctx->callstack;


	CT_LOG("objects", "Garbage collection phase 1: marking\n");

	// marking
	for (uint32_t i = 0; i < cs->size; i++) {
		CtCallFrame* frame = &cs->frames[i];

		for (uint32_t j = 0; j < sizeof(frame->file.atoms)/sizeof(frame->file.atoms[0]); j++) {
			if (frame->file.types[j] == CT_ATOM_OBJECT) {
				CtObject* o = frame->file.atoms[j].as_object;
				o->gcflag = true;
				if (o->kind == CtObjectKind_Slots) _ct_objmgr_scan_so((CtSlotsObject*) o);
			}
		}
	}

	CT_LOG("objects", "Garbage collection phase 2: sweeping\n");

	CT_LOG("objects", "Total objects to examine: %u\n", mgr->store_size);

	// sweeping
	for (uint32_t i = 0; i < mgr->store_size; i++) {

		CtObject* obj = mgr->objects_store[i];

		if (obj->gcflag) {
			obj->gcflag = false;
			continue;
		}

		free(obj);
		mgr->objects_store[i] = NULL;

		CT_LOG("objects", "Object [%p] unallocated.\n", obj);
	}

	// compacting
	uint32_t i = 0;
	uint32_t j = mgr->store_size - 1;

	while (true) {
		while (i < mgr->store_size && mgr->objects_store[i] != NULL) i++;
		while (i < j && mgr->objects_store[j] == NULL) j--;
		
		if (i >= j) break;

		mgr->objects_store[i] = mgr->objects_store[j];
		mgr->objects_store[j] = NULL;
	}

	mgr->store_size = i;

	CT_LOG("objects", "Total objects remaining: %u\n", mgr->store_size);
	
	CT_LOG("objects", "Garbage collection completed.\n");
}
#ifndef CUTE_OBJECT_MANAGER_H
#define CUTE_OBJECT_MANAGER_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "core/context.h"
#include "objects/object.h"


struct CtObjectManager;
typedef struct CtObjectManager CtObjectManager;


struct CtObjectManager {
	CtObject**              objects_store;
	uint32_t                store_size;
	uint32_t                store_cap;
	CtContext*              ctx;
};


// Startup the object manager.
void
ct_om_init(CtObjectManager* mgr);

// Add a context as root in object manager
void
ct_om_add_context(CtObjectManager* mgr, CtContext* ctx);

// End the Object manager and all its resources.
void
ct_om_end(CtObjectManager* mgr);

// Allocate a new slots object.
CtSlotsObject*
ct_om_create_so(CtObjectManager* mgr, uint32_t slot_count);

// Allocate a new slots object.
CtBytesObject*
ct_om_create_bo(CtObjectManager* mgr, uint32_t len);

// Delete an object.
void
ct_om_delete(CtObjectManager* mgr, CtObject* obj);

// Create a shallow copy of an object
// CtObject*
// ct_om_copy(CtObjectManager* manager, CtObject* obj);


// triggers gc
void
ct_om_collect(CtObjectManager* mgr);

#endif // CUTE_OBJECT_MANAGER_H
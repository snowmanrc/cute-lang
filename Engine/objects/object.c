#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "core/context.h"
#include "objects/object.h"
#include "objects/manager.h"
#include "utils/utils.h"


CtTypedAtom
ct_obj_get(CtObject* obj, uint32_t index) {

	if (index >= obj->size) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return (CtTypedAtom){CT_ATOM_PRIMITIVE, (CtAtom){0}};
	}

	return (CtTypedAtom){ct_obj_types(obj)[index], ct_obj_atoms(obj)[index]};
}


void
ct_obj_set(CtObject* obj, uint32_t index, CtTypedAtom atom) {

	if (index >= obj->size) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return;
	}

	if (ct_obj_types(obj) == CT_ATOM_PRIMITIVE && atom.type == CT_ATOM_OBJECT) {
		obj->refcount++; // todoo: replace with bit set
	}

	ct_obj_atoms(obj)[index] = atom.atom;
	ct_obj_types(obj)[index] = atom.type;
}

// Get a byte in the container.
uint8_t
ct_obj_get_byte(CtObject* obj, uint32_t index) {

	if (index >= obj->size * sizeof(CtAtom)) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return 0;
	}

	return ((uint8_t*)ct_obj_atoms(obj))[index];
}

// Set a byte in the container.
void
ct_obj_set_byte(CtObject* obj, uint32_t index, uint8_t byte) {
	
	if (index >= obj->size * sizeof(CtAtom)) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->size
		);
		return;
	}

	((uint8_t*)ct_obj_atoms(obj))[index] = byte;
	ct_obj_types(obj)[index/sizeof(CtAtom)] = CT_ATOM_PRIMITIVE;
	// object might be overwritten here
}

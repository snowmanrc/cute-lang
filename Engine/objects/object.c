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

	return (CtTypedAtom){ct_obj_get_type(obj, index), ct_obj_atoms(obj)[index]};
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
	
	ct_obj_atoms(obj)[index] = atom.atom;
	ct_obj_set_type(obj, index, atom.type);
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
	ct_obj_set_primtype(obj, index/sizeof(CtAtom));
	// object might be overwritten here
}

void
ct_obj_load_data(CtObject* obj, uint32_t offset, const uint8_t* data, uint32_t count) {

	if (offset + count - 1 >= obj->size * sizeof(CtAtom)) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"DataOverflow",
			"Object [%p] not large enought #%u (>= %u)", obj, count, obj->size
		); // todoo fix
		return;
	}
	memcpy((uint8_t*)ct_obj_atoms(obj) + offset, data, count);

	uint32_t slots_affected = (count + sizeof(CtAtom) - 1) / sizeof(CtAtom);

	for (uint32_t i = offset / 8; i < slots_affected; i++) ct_obj_set_primtype(obj, i);
	// todoo: can be more performant

	CT_LOG("objects", "Object [%p] loaded %u bytes from datablob.\n", obj, count);
}
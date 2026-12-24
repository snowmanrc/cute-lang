
#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "core/context.h"
#include "utils/utils.h"

#include "objects/object.h"
#include "objects/slot.h"


// Get an atom at a specific index
CtTypedAtom
ct_so_get(CtSlotsObject* obj, uint32_t index) {
    
    if (index >= obj->count) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->count
		);
		return (CtTypedAtom){CT_ATOM_PRIMITIVE, (CtAtom){0}};
	}

	return (CtTypedAtom){ct_so_get_type(obj, index), ct_so_atoms(obj)[index]};
}


// Set an atom at a specific index
void
ct_so_set(CtSlotsObject* obj, uint32_t index, CtTypedAtom atom) {

    if (index >= obj->count) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->count
		);
		return;
	}
	
	ct_so_atoms(obj)[index] = atom.atom;
	ct_so_set_type(obj, index, atom.type);
}
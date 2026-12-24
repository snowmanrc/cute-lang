
#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "core/context.h"
#include "utils/utils.h"

#include "objects/object.h"
#include "objects/bytes.h"


void
ct_bo_set_len(CtBytesObject* obj, uint32_t l) {
	if (l > obj->cap) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"TooLarge",
			"Can not access container slot #%u (>= %u)", index, obj->len
		);
		return;
	}
	obj->len = l;
}


uint8_t
ct_bo_get_byte(CtBytesObject* obj, uint32_t index) {
    if (index >= obj->len) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->len
		);
		return 0;
	}
    
	return (ct_bo_data(obj))[index];
}


void
ct_bo_set_byte(CtBytesObject* obj, uint32_t index, uint8_t byte) {
    if (index >= obj->len) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"Access",
			"Can not access container slot #%u (>= %u)", index, obj->len
		);
		return;
	}

	ct_bo_data(obj)[index] = byte;
}


// Load an object with specific data starting from offset. Will FAIL if object is not large enough.
void
ct_bo_load_data(CtBytesObject* obj, uint32_t offset, const uint8_t* data, uint32_t count) {
    if (offset + count - 1 >= obj->len) {
		CT_ERROR_ENGINE(
			ct_thread_error,
			"Container",
			"DataOverflow",
			"Object [%p] not large enought #%u (>= %u)", obj, count, obj->len
		); // todoo fix
		return;
	}

	memcpy((uint8_t*)ct_bo_data(obj) + offset, data, count);


	CT_LOG("objects", "Object [%p] loaded %u bytes from datablob.\n", obj, count);
}


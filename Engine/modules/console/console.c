#include <stdint.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "common/atom.h"
#include "common/config.h"
#include "core/context.h"
#include "modules/console/backend.h"
#include "modules/definitions.h"
#include "objects/manager.h"
#include "objects/object.h"
#include "objects/bytes.h"


static inline CtBytesObject*
_newbuffer(CtModuleFuncArg* arg, uint64_t capacity) {
	CT_ASSERT(capacity <= UINT32_MAX, "Console buffer capacity exceeds BytesObject limit");
	return ct_om_create_bo(&arg->engine->objects, (uint32_t)capacity);
}


void
ct_m_console_write(CtModuleFuncArg* arg) {
	
	CT_MODULE_ARG(uint32_t stream, 0, as_uint, CT_ATOM_PRIMITIVE);
	CT_MODULE_ARG(CtObject* obj, 1, as_object, CT_ATOM_OBJECT);
	CT_ASSERT(obj->kind == CtObjectKind_Bytes, "Console write expects a BytesObject");
	
	CtBytesObject* text = (CtBytesObject*) obj;
	uint64_t size = text->limit;
	uint8_t* data = ct_bo_data(text);
	uint64_t bytes_written = 0;

	CtConsoleStatus status = ct_b_console_write(stream, data, size, &bytes_written);
	if (status != CtBConsoleStatus_Ok) {
		exit(3);
	}

	CtTypedAtom result = {
		.type = CT_ATOM_PRIMITIVE,
		.atom = {.as_uint = bytes_written},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_writechar(CtModuleFuncArg* arg) {
	CT_MODULE_ARG(uint32_t stream, 0, as_uint, CT_ATOM_PRIMITIVE);
	CT_MODULE_ARG(uint8_t character, 1, as_uint, CT_ATOM_PRIMITIVE);

	CtConsoleStatus status = ct_b_console_writebyte(stream, character);
	if (status != CtBConsoleStatus_Ok) {
		exit(3);
	}

	CtTypedAtom result = {
		.type = CT_ATOM_PRIMITIVE,
		.atom = {.as_uint = 1},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_read(CtModuleFuncArg* arg) {
	CT_MODULE_ARG(uint64_t capacity, 0, as_uint, CT_ATOM_PRIMITIVE);

	CtBytesObject* buffer = _newbuffer(arg, capacity);
	uint8_t* data = ct_bo_data(buffer);
	uint64_t bytes_read = 0;

	CtConsoleStatus status = ct_b_console_read(data, capacity, &bytes_read);
	if (status != CtBConsoleStatus_Ok && status != CtBConsoleStatus_EOF) {
		exit(3);
	}

	CT_ASSERT(bytes_read <= buffer->length, "Console read exceeded BytesObject capacity");
	ct_bo_set_limit(buffer, (uint32_t)bytes_read);

	CtTypedAtom result = {
		.type = CT_ATOM_OBJECT,
		.atom = {.as_object = (CtObject*)buffer},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_readchar(CtModuleFuncArg* arg) {
	uint8_t character = 0;
	CtConsoleStatus status = ct_b_console_readbyte(&character);

	if (status != CtBConsoleStatus_Ok && status != CtBConsoleStatus_EOF) {
		exit(3);
	}

	CtTypedAtom result = {
		.type = CT_ATOM_PRIMITIVE,
		.atom = {.as_uint = character},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_readline(CtModuleFuncArg* arg) {

	uint32_t capacity = 8;

	CtBytesObject* buffer = _newbuffer(arg, capacity);
	uint8_t* data = ct_bo_data(buffer);
	uint64_t bytes_read = 0;
	CtConsoleStatus status;

	while (true) {
		uint64_t bytes_read_now = 0;
		status = ct_b_console_readline(data + bytes_read, capacity - bytes_read, &bytes_read_now);
		bytes_read += bytes_read_now;

		if (status != CtBConsoleStatus_BufOverflow) {
			break;
		}

		uint64_t new_capacity = capacity == 0 ? 1 : capacity * 2;
		CT_ASSERT(new_capacity <= UINT32_MAX, "Console line buffer capacity overflow");

		CtBytesObject* new_buffer = _newbuffer(arg, new_capacity);
		uint8_t* new_data = ct_bo_data(new_buffer);
		memmove(new_data, data, bytes_read);

		buffer = new_buffer;
		data = new_data;
		capacity = new_capacity;
	}

	if (status != CtBConsoleStatus_Ok && status != CtBConsoleStatus_EOF) exit(3);

	CT_ASSERT(bytes_read <= buffer->length, "Console line read exceeded BytesObject capacity");
	ct_bo_set_limit(buffer, (uint32_t)bytes_read);

	CtTypedAtom result = {
		.type = CT_ATOM_OBJECT,
		.atom = {.as_object = (CtObject*)buffer},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_readall(CtModuleFuncArg* arg) {
	
	uint32_t capacity = 8;

	CtBytesObject* buffer = _newbuffer(arg, capacity);
	uint8_t* data = ct_bo_data(buffer);
	uint64_t bytes_read = 0;

	CtConsoleStatus status;

	while (true) {
		uint64_t bytes_read_now = 0;
		status = ct_b_console_readall(data + bytes_read, capacity - bytes_read, &bytes_read_now);
		bytes_read += bytes_read_now;

		if (status != CtBConsoleStatus_BufOverflow) {
			break;
		}

		uint64_t new_capacity = capacity == 0 ? 1 : capacity * 2;
		CT_ASSERT(new_capacity <= UINT32_MAX, "Console read buffer capacity overflow");

		CtBytesObject* new_buffer = _newbuffer(arg, new_capacity);
		uint8_t* new_data = ct_bo_data(new_buffer);
		memmove(new_data, data, bytes_read);

		buffer = new_buffer;
		data = new_data;
		capacity = new_capacity;
	}

	if (status != CtBConsoleStatus_Ok && status != CtBConsoleStatus_EOF) exit(3);

	CT_ASSERT(bytes_read <= buffer->length, "Console read exceeded BytesObject capacity");
	ct_bo_set_limit(buffer, (uint32_t)bytes_read);

	CtTypedAtom result = {
		.type = CT_ATOM_OBJECT,
		.atom = {.as_object = (CtObject*)buffer},
	};
	CT_MODULE_RETURN(result);
}


void
ct_m_console_flush(CtModuleFuncArg* arg) {
	CT_MODULE_ARG(uint32_t stream, 0, as_uint, CT_ATOM_PRIMITIVE);

	CtConsoleStatus status = ct_b_console_flush(stream);
	if (status != CtBConsoleStatus_Ok) {
		exit(3);
	}

	CtTypedAtom result = {
		.type = CT_ATOM_PRIMITIVE,
		.atom = {.as_uint = 0},
	};
	CT_MODULE_RETURN(result);
}

#ifndef CT_MODULE_CONSOLE_H
#define CT_MODULE_CONSOLE_H

#include <stdio.h>
#include <stdint.h>
#include "common/atom.h"
#include "core/context.h"
#include "modules/console/backend.h"
#include "modules/module.h"
#include "modules/definitions.h"
#include "objects/manager.h"
#include "objects/object.h"


void
ct_m_console_write(CtModuleFuncArg* arg) {
    
    CtTypedAtom textobj;

    ct_ctx_load_atom(arg->currentctx, arg->arg_start_slot, &textobj.atom, (CtAtomType*) &textobj.type);

	if (textobj.type != CT_ATOM_OBJECT) {
		exit(3);
	}

    uint64_t size = ct_obj_get(textobj.atom.as_object, 0).atom.as_uint;
    uint8_t* data = (uint8_t*) ct_obj_atoms(textobj.atom.as_object) + 8;
	CtConsoleStatus status = ct_b_console_write(data, size);

	if (status == CtBConsoleStatus_Ok) return;

	if (status == CtBConsoleStatus_IOError) {
		exit(3);
	}
}

void
ct_m_console_readline(CtModuleFuncArg* arg) {

    uint8_t buffer[1024];
    uint64_t bytes_read;

	CtConsoleStatus status = ct_b_console_readline(buffer, sizeof(buffer), &bytes_read);

    CtObject* obj = ct_objmgr_create(&arg->engine->objects, (bytes_read + 7) / 8 + 1);

    ct_obj_set(obj, 0, (CtTypedAtom) {.atom.as_uint = bytes_read, .type=CT_ATOM_PRIMITIVE });
    ct_obj_load_data(obj, 8, buffer, bytes_read);

    ct_ctx_store_atom(arg->currentctx, arg->return_slot, (CtAtom) {.as_object=obj}, CT_ATOM_OBJECT);
    
	if (status == CtBConsoleStatus_Ok) return;

	if (status == CtBConsoleStatus_IOError) {
		exit(3);
	}
}

void
ct_m_console_error(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}

void
ct_m_console_flush(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}


CT_MODULE_DEFINE_MAP(console) = {
    [0] = ct_m_console_write,
    [1] = ct_m_console_readline,
    [2] = ct_m_console_error,
    [3] = ct_m_console_flush,
};


#endif // CT_MODULE_CONSOLE_H
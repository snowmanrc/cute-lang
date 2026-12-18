#ifndef CT_MODULE_CONSOLE_H
#define CT_MODULE_CONSOLE_H

#include <stdio.h>
#include <stdint.h>
#include "common/atom.h"
#include "core/context.h"
#include "modules/console/backend.h"
#include "modules/module.h"
#include "modules/definitions.h"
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
ct_m_console_read(CtModuleFuncArg* arg) {
    printf("Hello World\n");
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
    [1] = ct_m_console_read,
    [2] = ct_m_console_error,
    [3] = ct_m_console_flush,
};


#endif // CT_MODULE_CONSOLE_H
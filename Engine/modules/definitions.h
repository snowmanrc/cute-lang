#ifndef CT_MODULE_DEF_H
#define CT_MODULE_DEF_H

#include <stdint.h>
#include <stdlib.h>

#include "core/engine.h"
#include "core/context.h"

struct CtModuleFuncArg {
    CtEngine* engine;
    CtContext* currentctx;
    const uint32_t arg_start_slot;
    const uint32_t return_slot;
};

typedef struct CtModuleFuncArg CtModuleFuncArg;

#define CT_MODULE_DEFINE_MAP(NAME) CtModuleFunc _ct_ ## NAME ## _module_map[]
#define CT_MODULE_REFER_MAP(NAME) _ct_ ## NAME ## _module_map

#define CT_MODULE_FUNC_COUNT(NAME) (sizeof(CT_MODULE_REFER_MAP(NAME)) / sizeof(CT_MODULE_REFER_MAP(NAME)[0]))


#define CT_MODULE_ARG(DECL, OFFSET, FIELD, TYPE) \
	CtTypedAtom _ct_module_arg_##OFFSET; \
	ct_ctx_load_atom(arg->currentctx, arg->arg_start_slot + OFFSET, &_ct_module_arg_##OFFSET.atom, (CtAtomType*)&_ct_module_arg_##OFFSET.type); \
	if (_ct_module_arg_##OFFSET.type != TYPE) { \
		abort(); \
	} \
	DECL = _ct_module_arg_##OFFSET.atom.FIELD

#define CT_MODULE_RETURN(VALUE) \
	ct_ctx_store_atom(arg->currentctx, arg->return_slot, (VALUE).atom, (VALUE).type)

#endif // CT_MODULE_DEF_H

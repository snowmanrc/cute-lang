#ifndef CT_MODULE_DEF_H
#define CT_MODULE_DEF_H

#include <stdint.h>

#include "core/engine.h"
#include "core/context.h"

struct CtModuleFuncArg {
    const CtEngine* engine;
    const CtContext* currentctx;
    const uint32_t arg_start_slot;
    const uint32_t return_slot;
};

#define CT_MODULE_DEFINE_MAP(NAME) CtModuleFunc _ct_ ## NAME ## _module_map[]
#define CT_MODULE_REFER_MAP(NAME) _ct_ ## NAME ## _module_map

#define CT_MODULE_FUNC_COUNT(NAME) (sizeof(CT_MODULE_REFER_MAP(NAME)) / sizeof(CT_MODULE_REFER_MAP(NAME)[0]))

#endif // CT_MODULE_DEF_H
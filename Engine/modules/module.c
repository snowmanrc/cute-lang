#include <stdint.h>

#include "core/context.h"
#include "modules/module.h"
#include "modules/registry.h"
#include "utils/utils.h"


CtModuleFunc
ct_module_getfunc(uint64_t id) {
    uint32_t m = ct_module_getmodid(id);
    uint32_t f = ct_module_getfuncid(id);

    if (m >= CT_MODULE_COUNT) {
        CT_ERROR(
            ct_thread_error,
            "Module",
            "ModuleNotFound",
            "Module %u does not exist (module count: %u).", m, CT_MODULE_COUNT
        );
        return NULL;
    }

    CtModuleRegistryEntry entry = ct_module_registry[m];

    if (f >= entry.func_count) {
        CT_ERROR(
            ct_thread_error,
            "Module",
            "FunctionNotFound",
            "Function %u does not exist in module %u (function count: %u).", f, m, entry.func_count
        );
        return NULL;
    }

    CtModuleFunc func = entry.functions[f];

    return func;
}

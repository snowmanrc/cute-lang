#include <stdint.h>

#include "modules/module.h"
#include "modules/registry.h"


CtModuleFunc
ct_module_getfunc(uint64_t id) {
    uint32_t m = ct_module_getmodid(id);
    uint32_t f = ct_module_getfuncid(id);

    if (m >= CT_MODULE_COUNT) {
        printf("module not found");
        exit(1);
    }

    CtModuleRegistryEntry entry = ct_module_registry[m];

    if (f >= entry.func_count) {
        printf("function not found");
        exit(1);
    }

    CtModuleFunc func = entry.functions[f];

    return func;
}
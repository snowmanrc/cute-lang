#ifndef CT_MODULE_REGISTRY_H
#define CT_MODULE_REGISTRY_H

#include <stdint.h>

#include "modules/module.h"
#include "modules/definitions.h"

#include "modules/console/console.h"


typedef struct {
    uint32_t func_count;
    CtModuleFunc* functions;
} CtModuleRegistryEntry;

static CtModuleRegistryEntry ct_module_registry[] = {
    {CT_MODULE_FUNC_COUNT(console), (CT_MODULE_REFER_MAP(console))}
};

#define CT_MODULE_COUNT (sizeof(ct_module_registry)/sizeof(ct_module_registry)[0])

#endif // CT_MODULE_REGISTRY_H
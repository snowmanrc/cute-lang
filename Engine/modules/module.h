#ifndef CT_MODULE_H
#define CT_MODULE_H

#include <stdint.h>


struct CtModuleFuncArg;
typedef struct CtModuleFuncArg CtModuleFuncArg;

typedef void (*CtModuleFunc)(CtModuleFuncArg*);


static inline uint32_t 
ct_module_getmodid(uint64_t id) { 
    return (uint32_t)(id >> 32); 
}

static inline uint32_t 
ct_module_getfuncid(uint64_t id) { 
    return (uint32_t)id;
}

CtModuleFunc
ct_module_getfunc(uint64_t id);

#endif // CT_MODULE_H
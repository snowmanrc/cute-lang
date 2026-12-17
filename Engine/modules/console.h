#ifndef CT_MODULE_CONSOLE_H
#define CT_MODULE_CONSOLE_H

#include <stdio.h>
#include <stdint.h>
#include "modules/module.h"
#include "modules/definitions.h"


void
_ct_m_console_write(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}

void
_ct_m_console_read(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}

void
_ct_m_console_error(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}

void
_ct_m_console_flush(CtModuleFuncArg* arg) {
    printf("Hello World\n");
}


CT_MODULE_DEFINE_MAP(console) = {
    [0] = _ct_m_console_write,
    [1] = _ct_m_console_read,
    [2] = _ct_m_console_error,
    [3] = _ct_m_console_flush,
};


#endif // CT_MODULE_CONSOLE_H
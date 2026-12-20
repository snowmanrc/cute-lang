#ifndef CT_MODULE_CONSOLE_H
#define CT_MODULE_CONSOLE_H

#include <stdint.h>
#include "common/atom.h"
#include "core/context.h"
#include "modules/module.h"
#include "modules/definitions.h"

#include "modules/console/backend.h"


void ct_m_console_write(CtModuleFuncArg* arg);

void
ct_m_console_writechar(CtModuleFuncArg* arg);

void
ct_m_console_read(CtModuleFuncArg* arg);

void
ct_m_console_readchar(CtModuleFuncArg* arg);

void
ct_m_console_readline(CtModuleFuncArg* arg);

void
ct_m_console_readall(CtModuleFuncArg* arg);

void
ct_m_console_flush(CtModuleFuncArg* arg);



CT_MODULE_DEFINE_MAP(console) = {
    [0] = ct_m_console_write,
    [1] = ct_m_console_writechar,
    [2] = ct_m_console_read,
    [3] = ct_m_console_readchar,
    [4] = ct_m_console_readline,
    [5] = ct_m_console_readall,
    [6] = ct_m_console_flush,
};


#endif // CT_MODULE_CONSOLE_H

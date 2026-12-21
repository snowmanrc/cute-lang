#ifndef CUTE_EXEC_H
#define CUTE_EXEC_H

/*

Executes a context, the heart of the engine.

*/

#include "core/engine.h"
#include "core/context.h"

void
ct_engine_exec(CtEngine* engine, CtContext* ctx);


#endif // CUTE_EXEC_H

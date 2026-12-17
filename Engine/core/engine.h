#ifndef CUTE_ENGINE_H
#define CUTE_ENGINE_H

#include <stdint.h>

#include "image/image.h"

#include "common/error.h"
#include "core/context.h"
#include "objects/manager.h"


typedef struct {
	int                 argc;
	char**              argv;
	CtImage             image;
	CtError             error;
	CtObjectManager     objects;
	bool                is_image_loaded;
	bool                has_error;
	uint8_t             exit_code;
} CtEngine;


// Intialize the engine
void
ct_engine_init(CtEngine* engine, int argc, char** argv);

// End the engine and free all resources
void
ct_engine_end(CtEngine* engine);

// Load an image file.
void
ct_engine_load(CtEngine* engine, const char* filepath);

// Create a new context
CtContext*
ct_engine_newctx(CtEngine* engine, uint32_t proc_id);

// Run a context
void
ct_engine_runctx(CtEngine* engine, CtContext* ctx);

// Call a module function
void
ct_engine_modcall(CtEngine* engine, CtContext* ctx, uint64_t id, uint8_t arg_start_slot, uint8_t return_slot);


#endif // CUTE_ENGINE_H

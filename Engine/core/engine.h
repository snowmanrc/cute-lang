#ifndef CUTE_ENGINE_H
#define CUTE_ENGINE_H

/*

The main engine implementation. Handles orchestration and execution.

*/

#include <stdint.h>

#include "common/error.h"

#include "core/context.h"
#include "image/image.h"
#include "objects/manager.h"


typedef struct {
	int                 argc; 
	char**              argv; // argc, argv from main.
	CtImage             image; // the image loaded
	CtObjectManager     objects; // global object manager
	CtError             error;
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

// Create a new context. Takes the starting procedure ID.
CtContext*
ct_engine_newctx(CtEngine* engine, uint32_t proc_id);

// Run a context. Initializes the prerequisites, passes it for execution and does cleanup after it finishes.
void
ct_engine_runctx(CtEngine* engine, CtContext* ctx);

// Call a module function // todoo: should not be here
void
ct_engine_modcall(CtEngine* engine, CtContext* ctx, uint64_t id, uint8_t arg_start_slot, uint8_t return_slot);


#endif // CUTE_ENGINE_H

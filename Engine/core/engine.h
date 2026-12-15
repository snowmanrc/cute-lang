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
	CtObjectManager     object_mgr;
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

// Run the engine after initialization
void
ct_engine_run(CtEngine* engine);

// Run the engine with a custom context
void
ct_engine_run_context(CtEngine* engine, CtContext* ctx);



#endif // CUTE_ENGINE_H

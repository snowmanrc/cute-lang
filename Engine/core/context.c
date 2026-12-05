#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "common/atom.h"
#include "common/config.h"
#include "common/error.h"

#include "objects/object.h"
#include "utils/utils.h"

#include "context.h"


thread_local CtError ct_thread_error;

// Call Stack helpers

// initialize a call stack
static inline void
_ct_ctx_init_call_stack(CtCallStack* s) {
    s->size     = 0;
    s->capacity = CT_CONF_CALLSTACK_SIZE;
	s->frames = malloc(sizeof(CtCallFrame) * s->capacity);
}

// delete the call stack
static inline void 
_ct_ctx_del_call_stack(CtCallStack* s) {
    s->size    = 0;
    s->capacity = 0;
	if (s->frames) free(s->frames);
}

// get a new call frame. returns NULL if the callstack is full
static inline CtCallFrame*
_ct_ctx_get_new_frame(CtCallStack* s) {	
	if (s->size >= s->capacity) return NULL;
	return &s->frames[s->size++];
}

// pop a frame from the call stack and return it. returns NULL if the callstack is empty
static inline CtCallFrame* 
_ct_ctx_pop_frame(CtCallStack* s) {
    if (s->size > 0) {
		return &s->frames[--s->size];
	};	
	return NULL;
}

// get the top frame from the callstack
static inline CtCallFrame* 
_ct_ctx_get_top_frame(CtCallStack* s) {
    if (s->size > 0) {
		return &s->frames[s->size-1];
	};	
	return NULL;
}


// context methods

CtContext*
ct_ctx_new(const CtImage* img,  uint32_t procedure_id) {
	CtContext* ctx = (CtContext*) malloc(sizeof(CtContext));
	
	CtObjectManager mgr;

	*ctx = (CtContext) {
		.image = img,
		.running = true
	};

	ct_obj_init_mgr(&mgr);

	_ct_ctx_init_call_stack(&ctx->callstack);
	ct_ctx_call_procedure(ctx, procedure_id, 0, 0);
	return ctx;
}


void
ct_ctx_del(CtContext* ctx) {
	_ct_ctx_del_call_stack(&ctx->callstack);
}


void
ct_ctx_call_procedure(CtContext* ctx, uint32_t procedure_id, uint8_t arg_start_slot, uint8_t return_slot) {

	// checking if the call stack is full
	// if full, then recursion depth has been reached
	if (ctx->callstack.size >= CT_CONF_CALLSTACK_SIZE) {
		
		CT_ERROR_ENGINE(
			ct_thread_error, 
			"Engine", 
			"RecursionDepth", 
			"Recursion depth reached. Too many calls. (%u)", CT_CONF_CALLSTACK_SIZE
		);

		return;
	};

	// not a valid procedure
	if (procedure_id >= ctx->image->header.procedure_count) {

		CT_ERROR_ENGINE(
			ct_thread_error, 
			"Engine", 
			"InvalidProcedure", 
			"Procedure %u does not exist.", procedure_id
		);

		return;
	}


	CtImageProcedure proc = ctx->image->procedure_table[procedure_id];

	// checks if the root procedure requires arguments
	if ((ctx->current_frame == NULL) && proc.arg_count != 0) {
		CT_ERROR_ENGINE(
			ct_thread_error, 
			"Engine", 
			"TooManyArguments", 
			"Arguments requested by procedure(%u) but it is the root procedure called: '%u' (>0)", procedure_id, proc.arg_count
		);
		return;
	}

	// check if it demands more arguments then required
	// todo: proc.arg_count should be uint8 so this check does not need to be made
	if (proc.arg_count >= CT_CONF_FIXED_SLOT_COUNT) {
		CT_ERROR_ENGINE(
			ct_thread_error, 
			"Engine", 
			"TooManyArguments", 
			"Too many arguments requested by procedure(%u): '%u' (>=%u)", procedure_id, proc.arg_count, CT_CONF_FIXED_SLOT_COUNT
		);
		return;
	};


	// allocates a new frame for our function
	CtCallFrame* frame = _ct_ctx_get_new_frame(&ctx->callstack);

	frame->procedure_id = procedure_id;
	frame->object_field_count = 0;
	frame->return_ip = ctx->ip;
	frame->return_value_slot = return_slot;
	frame->args_count = proc.arg_count;
	
	memset(frame->file.types, 0, CT_CONF_FIXED_SLOT_COUNT);

	for (size_t i = 0; i < proc.arg_count; i++) {
		frame->file.atoms[i] = ctx->current_frame->file.atoms[arg_start_slot + i];
		frame->file.types[i] = ctx->current_frame->file.types[arg_start_slot + i];

		if (frame->file.types[i] == CT_ATOM_OBJECT) {
			ct_obj_inc_ref(&ctx->objects, frame->file.atoms[i].as_object);
			frame->object_field_count++;
		}
	};
	
	ctx->current_frame = _ct_ctx_get_top_frame(&ctx->callstack);
	ctx->ip = proc.bytecode_index;
	
	CT_LOG(
		"context", 
		"Called procedure(%u) with %u arguments passed from previous frame's slot %d. Jumped to address %u.\n", 
		procedure_id, proc.arg_count, arg_start_slot, proc.bytecode_index
	);
}


void
ct_ctx_return_procedure(CtContext* ctx, CtAtom returned_atom, CtAtomType returned_atom_type) {

	// the procedure to be returned from
	CtCallFrame* frame = _ct_ctx_pop_frame(&ctx->callstack);
	// the caller procedure
	ctx->current_frame = _ct_ctx_get_top_frame(&ctx->callstack);

	if (ctx->current_frame == NULL) {
		ctx->running = false;
		ctx->exit_code = returned_atom.as_uint;
		return;
	}
	
	ctx->ip = frame->return_ip;
	ct_ctx_store_atom(ctx, frame->return_value_slot, returned_atom, returned_atom_type);

	for (size_t i = 0; i < CT_CONF_FIXED_SLOT_COUNT && frame->object_field_count; i++) {
		if (frame->file.types[i] == CT_ATOM_OBJECT) {
			ct_obj_dec_ref(&ctx->objects, frame->file.atoms[i].as_object);
			frame->object_field_count--;
		}
	};

	CT_LOG("context", "Returned from procedure(%u) with return value: 0x%lx\n", frame->procedure_id, returned_atom.raw);
}


const uint8_t*
ct_ctx_read_data(CtContext* ctx, uint32_t index) {

	if (index >= ctx->image->header.data_blob_size) {
		CT_ERROR_ENGINE(
			ct_thread_error, 
			"Engine", 
			"InvalidAccess", 
			"Cannot access data.", NULL
		);
		return NULL;
	}

	return (ctx->image->data_blob + index);
};


CtObjectManager*
ct_ctx_get_object_manager(CtContext* ctx) {
	return &ctx->objects;
}
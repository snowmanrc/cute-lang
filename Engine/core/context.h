#ifndef ENGINE_CONTEXT_H
#define ENGINE_CONTEXT_H

/*

Context holds the current state of execution for a single thread. Each thread gets its own context.

*/

#include <stdint.h>
#include <threads.h>

#include "common/atom.h"
#include "common/error.h"

#include "image/image.h"


#define CT_FRAME_SLOT_COUNT 256
#define CT_FRAME_TYPES_BITMAP_SIZE CT_FRAME_SLOT_COUNT / 8

extern thread_local CtError ct_thread_error;


// Array of atoms and their types. For use in call frames
typedef struct {
	CtAtom           atoms[CT_FRAME_SLOT_COUNT];
	CtAtomTypeSize   types[CT_FRAME_SLOT_COUNT];
} CtAtomFile;


// a call frame
typedef struct {
	uint32_t            procedure_id; // the called procedure
	uint32_t            return_ip;
	uint8_t             args_count; // the number of args copied into the first slots
	uint8_t             return_value_slot;
	CtAtomFile          file;
} CtCallFrame;


// call stack
// the callstack is allocated on the heap, could inline it as a static var.
typedef struct {
	CtCallFrame* frames;
	uint32_t     size;
	uint32_t     capacity;
} CtCallStack;


// context specifies the state of execution. 
struct CtContext {
	const CtImage*          image; // the image that this context refers to
	CtCallStack             callstack; // the callstack for procedures for this context
	CtCallFrame*            current_frame; // the current call frame, refers to the procedure currently being executed
	uint64_t                ip; // instruction pointer
	double                  cmp_diff; // comparison variable for the CMP instructions
	bool                    running; // whether the context is being ran or not
	uint8_t                 exit_code; // exit code for this context
};


typedef struct CtContext CtContext;

// Create a new context. Requires the image to be ran and the starting procedure.
CtContext*
ct_ctx_new(CtImage* img, uint32_t procedure_id);

// Free the context and its resources.
void
ct_ctx_del(CtContext* ctx);

// Set up a callframe, copy the specified arguments from the caller's frame and return value to the specified return slot.
void
ct_ctx_call_procedure(CtContext* ctx, uint32_t procedure_id, uint8_t arg_start_slot, uint8_t return_slot);

// Return from the last called procedure.
void
ct_ctx_return_procedure(CtContext* ctx, CtAtom returned_atom, CtAtomType returned_atom_type);


// Read data from the data blob of the image. len is used to check whether there is this much data available
const uint8_t*
ct_ctx_read_data(CtContext* ctx, uint32_t offset, uint32_t len);


// Store an atom at a specified slot in the CURRENT call frame.
static inline void
ct_ctx_store_atom(CtContext* ctx, uint8_t slot, CtAtom atom, CtAtomType type) {
	ctx->current_frame->file.atoms[slot] = atom;
	ctx->current_frame->file.types[slot] = type;
};

// Load an atom from a specified index from the CURRENT call frame.
static inline void
ct_ctx_load_atom(CtContext* ctx, uint8_t slot, CtAtom* atom, CtAtomType* type) {
	*atom = ctx->current_frame->file.atoms[slot];
	*type = ctx->current_frame->file.types[slot];
};

// Move an atom from one slot to another in the CURRENT call frame.
static inline void
ct_ctx_move_atom(CtContext* ctx, uint8_t src_slot, uint8_t dest_slot) {
	ctx->current_frame->file.atoms[dest_slot] = ctx->current_frame->file.atoms[src_slot];
	ctx->current_frame->file.types[dest_slot] = ctx->current_frame->file.types[src_slot];
};

#endif // ENGINE_CONTEXT_H

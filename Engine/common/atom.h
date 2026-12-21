#ifndef CUTE_ATOM_H
#define CUTE_ATOM_H

/*

Holds the definiton for the "atom", the smallest unit of data that the engine can operate on.
A single atom equals 8 bytes.

*/


#include <stdbool.h>
#include <stdint.h>


// Type of the atom
// Primitive means that the atom IS the data
// Object means that the atom holds a reference TO the data
typedef enum {
	CT_ATOM_PRIMITIVE = 0x0,
	CT_ATOM_OBJECT    = 0x1
} CtAtomType;


// The size of the atom type enum. Used so that the size is fixed and defined across structs and arrays
typedef uint8_t CtAtomTypeSize;


// Forward declaration of CtObject.
// Full definition exists in objects/
struct CtObject;
typedef struct CtObject CtObject;


// The atom defintion, its just a union with size of 8 bytes
typedef union {
	uint64_t             raw;
	int64_t              as_int;
	uint64_t             as_uint;
	double               as_float;
	uint64_t             as_bool;
	struct CtObject*     as_object;
} CtAtom;


// Holds both the atom and its type. Used in return types.
typedef struct {
	CtAtomTypeSize type;
	CtAtom         atom;
} CtTypedAtom;


#endif // CUTE_ATOM_H
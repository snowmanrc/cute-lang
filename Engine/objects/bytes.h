#ifndef CUTE_OBJECT_BYTES_H
#define CUTE_OBJECT_BYTES_H

#include <stdint.h>

#include "common/atom.h"
#include "common/config.h"
#include "utils/utils.h"

#include "objects/object.h"


/*

Methods for the bytes object.

ct_bo_*

*/

// Provides the inlined bytes array of the object
static inline uint8_t*
ct_bo_data(CtBytesObject* obj) {
    return (uint8_t*) obj + sizeof(CtBytesObject);
}

// Get the capacity of the bytes object
static inline uint32_t
ct_bo_get_cap(CtBytesObject* obj) {
    return obj->cap;
}

// Get the length of the bytes object
static inline uint32_t
ct_bo_get_len(CtBytesObject* obj) {
    return obj->len;
}


// Set the length of the bytes object
void
ct_bo_set_len(CtBytesObject* obj, uint32_t l);

// Get a byte at a specific index
uint8_t
ct_bo_get_byte(CtBytesObject* obj, uint32_t index);

// Set a byte at a specific index. Removes the object tag if there was an object there.
void
ct_bo_set_byte(CtBytesObject* obj, uint32_t index, uint8_t byte);

// Load an object with specific data starting from offset. Will FAIL if object is not large enough.
void
ct_bo_load_data(CtBytesObject* obj, uint32_t offset, const uint8_t* data, uint32_t count);


#endif // CUTE_OBJECT_BYTES_H

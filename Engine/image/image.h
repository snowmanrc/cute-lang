#ifndef CUTE_IMAGE_H
#define CUTE_IMAGE_H


#include <stdint.h>
#include <string.h>

#include "common/instr.h"

// versioning
typedef struct {
	uint32_t major;
	uint32_t minor;
	uint32_t patch;
} CtVersion;

static const CtVersion ct_version = {0, 0, 0}; // todoo: should not be here

// Spells out "cute"
static const uint32_t ct_magic_id = 0x63757465; 


// The image header, always occurs at the start of the image file
typedef struct {
	uint32_t magic_id;
	CtVersion version;
	uint32_t data_blob_size;
	uint32_t procedure_count;
	uint32_t instruction_count;
} CtImageHeader;


// An entry for a procedure. Only takes the bare minimum required.
// The ID of the procedure is its index in the procedure table.
typedef struct {
	uint32_t bytecode_index;
	uint32_t arg_count;
} CtImageProcedure;


typedef uint8_t CtDataBlobUnit;


/*
The image format.

[header]
	[magic] (32)
	[version] (32,32,32)
	[data blob size] (32)
	[procedure count] (32)
	[instruction count] (32)
[datablob]
	[unit] (8)
	...
[procedure table]
	[procedure entry] (32, 32)
	...
[instruction pool]
	[instruction/data] (8)
	...
[end]

*/
typedef struct {
	CtImageHeader       header;
	CtDataBlobUnit*     data_blob;
	CtImageProcedure*   procedure_table;
	CtInstrSize*        instruction_pool;
} CtImage;


typedef enum {
	CT_IMAGE_STATUS_SUCCESS = 0x0,
	CT_IMAGE_STATUS_FILE_NOT_FOUND = 0x1,
	CT_IMAGE_STATUS_CORRUPTED_IMAGE = 0x2,
	CT_IMAGE_STATUS_VERSION_MISTMATCH = 0x3,
	CT_IMAGE_STATUS_READ_WRITE_FAILURE = 0x4,
} CtImageStatus;


// Write an already initialized image to a file.
CtImageStatus
ct_image_dump(CtImage *img, const char *filepath);

// Load an image from a file.
CtImageStatus
ct_image_load(CtImage *img, const char *filepath);

// Free the image's resources.
void 
ct_image_free(CtImage *img);

// Prints the contents of the image. Maybe used for debugging by piping the formatted output to a file.
void 
ct_image_print(const CtImage* image);


#if defined(__BYTE_ORDER__) && (__BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__)
#define CT_HOST_IS_LITTLE_ENDIAN 1
#else
#define CT_HOST_IS_LITTLE_ENDIAN 0
#endif



// Convert big endian to little endian while perserves little endian values.
// Always use this when reading/writing an integer to an image file. 
// This is to ensure that the image file is always in little endian format, regardless of the host architecture.
static inline uint32_t
ct_image_byteswap_u32(uint32_t value) {

	#if CT_HOST_IS_LITTLE_ENDIAN

	return value;
	
	#else

	uint8_t* be = (uint8_t*) &value;
	uint32_t le = (
		((uint32_t) be[3]) << 24 |
		((uint32_t) be[2]) << 16 |
		((uint32_t) be[1]) << 8  |
		((uint32_t) be[0])
	);
	return le;

	#endif // CT_HOST_IS_BIG_ENDIAN

}

// Convert big endian u64 to little endian u64 while perserves little endian values.
static inline uint64_t
ct_image_byteswap_u64(uint64_t value) {

	#if CT_HOST_IS_LITTLE_ENDIAN

	return value;

	#else

	uint8_t* be = (uint8_t*) &value;
	uint64_t le = (
		((uint64_t) be[7]) << 56 |
		((uint64_t) be[6]) << 48 |
		((uint64_t) be[5]) << 40 |
		((uint64_t) be[4]) << 32 |
		((uint64_t) be[3]) << 24 |
		((uint64_t) be[2]) << 16 |
		((uint64_t) be[1]) << 8  |
		((uint64_t) be[0])
	);

	return le;

	#endif // CT_HOST_IS_BIG_ENDIAN

}

// This is to ensure that the image file is always in little endian format, regardless of the host architecture.
static inline uint16_t
ct_image_byteswap_u16(uint16_t value) {

	#if CT_HOST_IS_LITTLE_ENDIAN

	return value;
	
	#else

	uint8_t* be = (uint8_t*) &value;
	uint16_t le = (
		((uint16_t) be[1]) << 8  |
		((uint16_t) be[0])
	);
	return le;

	#endif // CT_HOST_IS_BIG_ENDIAN

}

// Convert big endian f32 to little endian f32 while perserves little endian values.
static inline float
ct_image_byteswap_f32(float value) {
	#if CT_HOST_IS_LITTLE_ENDIAN
	
	return value;

	#else
	uint32_t as_int;
	memcpy(&as_int, &value, sizeof(uint32_t));
	as_int = ct_image_byteswap_u32(as_int);
	memcpy(&value, &as_int, sizeof(uint32_t));
	return value;

	#endif
}

// Convert big endian f64 to little endian f64 while perserves little endian values.
static inline double
ct_image_byteswap_f64(double value) {
	#if CT_HOST_IS_LITTLE_ENDIAN
	
	return value;

	#else
	uint64_t as_int;
	memcpy(&as_int, &value, sizeof(uint64_t));
	as_int = ct_image_byteswap_u64(as_int);
	memcpy(&value, &as_int, sizeof(uint64_t));
	return value;

	#endif
}

#endif // CUTE_IMAGE_H
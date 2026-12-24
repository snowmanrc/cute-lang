#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#include "common/config.h"
#include "common/instr.h"

#include "image/image.h"


CtImageStatus 
ct_image_dump(CtImage *img, const char *filepath) {

	FILE *fp = fopen(filepath, "wb");
	if (!fp) {return CT_IMAGE_STATUS_FILE_NOT_FOUND;}

	img->header.magic_id = ct_magic_id;
	memcpy(&img->header.version, CT_VERSION, sizeof(CT_VERSION));

	uint32_t items_written;

	items_written = fwrite(&img->header, sizeof(CtImageHeader), 1, fp);
	if (items_written != 1) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	items_written = fwrite(img->data_blob, sizeof(CtDataBlobUnit), img->header.data_blob_size, fp);
	if (items_written != img->header.data_blob_size) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	items_written = fwrite(img->procedure_table, sizeof(CtImageProcedure), img->header.procedure_count, fp);
	if (items_written != img->header.procedure_count) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	items_written = fwrite(img->instruction_pool, sizeof(CtInstrSize), img->header.instruction_count, fp);
	if (items_written != img->header.instruction_count) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	fclose(fp);
	return CT_IMAGE_STATUS_SUCCESS;
}


CtImageStatus 
ct_image_load(CtImage *img, const char *filepath) {

	// todoo: we could preserve on the malloc calls by just inlining the data in single malloc call and its easier than it seems too.
	// will help in cache or something

	FILE *fp = fopen(filepath, "rb");
	if (!fp) {return CT_IMAGE_STATUS_FILE_NOT_FOUND;}

	uint32_t items_read;

	items_read = fread(&img->header, sizeof(CtImageHeader), 1, fp);
	if (items_read != 1) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	if (img->header.magic_id != ct_magic_id) {
		return CT_IMAGE_STATUS_CORRUPTED_IMAGE;
	}

	if (memcmp(&img->header.version, &CT_VERSION, sizeof(CT_VERSION)) != 0) {
		img->header.magic_id = 0;
		return CT_IMAGE_STATUS_VERSION_MISTMATCH;
	}

	img->data_blob = malloc(sizeof(CtDataBlobUnit) * img->header.data_blob_size);
	items_read = fread(img->data_blob, sizeof(CtDataBlobUnit), img->header.data_blob_size, fp);
	if (items_read != img->header.data_blob_size) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	img->procedure_table = malloc(sizeof(CtImageProcedure) * img->header.procedure_count);
	items_read = fread(img->procedure_table, sizeof(CtImageProcedure), img->header.procedure_count, fp);
	if (items_read != img->header.procedure_count) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}

	img->instruction_pool = malloc(sizeof(CtInstrSize) * img->header.instruction_count);
	items_read = fread(img->instruction_pool, sizeof(CtInstrSize), img->header.instruction_count, fp);
	if (items_read != img->header.instruction_count) {return CT_IMAGE_STATUS_READ_WRITE_FAILURE;}
	
	fclose(fp);
	return CT_IMAGE_STATUS_SUCCESS;
};


void 
ct_image_free(CtImage* img)
{
	img->header.data_blob_size = 0;
	img->header.procedure_count = 0;
	img->header.instruction_count = 0;


	if (img->data_blob != NULL) {
		free(img->data_blob);
		img->data_blob = NULL;
	}

	if (img->procedure_table != NULL) {
		free(img->procedure_table);
		img->procedure_table = NULL;
	}

	if (img->instruction_pool != NULL) {
		free(img->instruction_pool);
		img->instruction_pool = NULL;
	}
};



void ct_image_print(const CtImage* image) {

    printf("================ [ CtImage ] ================\n");
    printf("Header:\n");
    printf("  Magic ID:          0x%08X\n", image->header.magic_id);
    printf("  Version:           %d.%d.%d\n", image->header.version[0], image->header.version[1], image->header.version[2]);
    printf("  Data Blob Size:    0x%08X (%u bytes)\n", image->header.data_blob_size, image->header.data_blob_size);
    printf("  Procedure Count:   0x%X (%u)\n", image->header.procedure_count, image->header.procedure_count);
    printf("  Instruction Count: 0x%X (%u)\n", image->header.instruction_count, image->header.instruction_count);
    printf("---------------------------------------------\n");

    printf("Data Blob:\n");
    if (image->data_blob && image->header.data_blob_size > 0) {
        for (uint32_t i = 0; i < image->header.data_blob_size; ++i) {
            printf("  Blob [%08X]: 0x%02X\n", i, image->data_blob[i]);
        }
    } else {
        printf("  (empty or null data blob)\n");
    }

    printf("---------------------------------------------\n");
    printf("Procedure Table:\n");
    if (image->procedure_table && image->header.procedure_count > 0) {
        for (uint32_t i = 0; i < image->header.procedure_count; ++i) {
            printf("  Proc [%04X]: Bytecode Index = 0x%08X, Arg Count = 0x%X (%u)\n",
                   i,
                   image->procedure_table[i].bytecode_index,
                   image->procedure_table[i].arg_count,
                   image->procedure_table[i].arg_count);
        }
    } else {
        printf("  (empty or null procedure table)\n");
    }

    printf("---------------------------------------------\n");
    printf("Instruction Pool:\n");
    if (image->instruction_pool && image->header.instruction_count > 0) {
        for (uint32_t i = 0; i < image->header.instruction_count; ++i) {
            printf("  Instr [%08X]: 0x%02X\n",
                   i,
                   image->instruction_pool[i]);
        }
    } else {
        printf("  (empty or null instruction pool)\n");
    }
    printf("=============================================\n");
}
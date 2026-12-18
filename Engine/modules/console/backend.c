#include <stdint.h>
#include <stdio.h>

#include "modules/console/backend.h"

CtConsoleStatus
ct_b_console_write(const uint8_t* data, uint64_t count) {
	
	if (data == NULL || count == 0) return CtBConsoleStatus_Ok; // should really do something else

	uint32_t bytes_written = fwrite(data, sizeof(uint8_t), count, stdout);

	if (bytes_written != count) return CtBConsoleStatus_IOError;

    fflush(stdout);
	return CtBConsoleStatus_Ok;
}
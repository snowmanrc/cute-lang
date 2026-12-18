#ifndef CT_CONSOLE_BACKEND_H
#define CT_CONSOLE_BACKEND_H

#include <stdint.h>
#include <stdio.h>


typedef enum {
	CtBConsoleStatus_Ok,
	CtBConsoleStatus_IOError,
	CtBConsoleStatus_EOF,
	CtBConsoleStatus_BufOverflow,
} CtConsoleStatus;


// Write data to stdout. count is the number of the data in bytes.
// Can return Ok, IOError
CtConsoleStatus
ct_b_console_write(const uint8_t* data, uint64_t count);


#endif // CT_CONSOLE_BACKEND_H
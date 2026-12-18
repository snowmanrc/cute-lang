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


// Write data to stdout. 
// + data -> the byte buffer to write
// + count -> the number of the data in bytes.
// Returns: Ok, IOError
CtConsoleStatus
ct_b_console_write(const uint8_t* data, uint64_t count);


// Read data from stdin to a buffer
// + data -> the byte buffer to write
// + count -> the number of the data in bytes.
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_readline(uint8_t* data, uint64_t cap, uint64_t* bytes_read);


#endif // CT_CONSOLE_BACKEND_H
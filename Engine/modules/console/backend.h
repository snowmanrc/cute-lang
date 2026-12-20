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


// Write data to stdout(1) or stderr(2)
// + data -> the byte buffer to write
// + count -> the number of the data in bytes.
// Returns: Ok, IOError
CtConsoleStatus
ct_b_console_write(uint32_t stream, const uint8_t* data, uint64_t count, uint64_t* bytes_written);


// Write data to stdout(1) or stderr(2)
// + data -> the byte buffer to write
// + count -> the number of the data in bytes.
// Returns: Ok, IOError
CtConsoleStatus
ct_b_console_writebyte(uint32_t stream, const uint8_t byte);


// Read data from stdin to a buffer
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_read(uint8_t* buf, uint64_t n, uint64_t* bytes_read);


// Read data from stdin to a buffer
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_readbyte(uint8_t* byte);


// Read a line from stdin to a buffer, returns BufOverflow if there is not enough storage.
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_readline(uint8_t* buf, uint64_t cap, uint64_t* bytes_read);


// Read everything from stdin to a buffer, returns BufOverflow if there is not enough storage.
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_readall(uint8_t* buf, uint64_t cap, uint64_t* bytes_read);


// Flushes the stdout(1) or stderr(2)
CtConsoleStatus
ct_b_console_flush(uint32_t stream);


#endif // CT_CONSOLE_BACKEND_H
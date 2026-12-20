#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "modules/console/backend.h"
#include "common/config.h"


CtConsoleStatus
ct_b_console_write(uint32_t stream, const uint8_t* data, uint64_t count, uint64_t* bytes_written) {

	CT_ASSERT(stream == 0 || stream == 1, "Console stream should be 0 or 1");

	FILE* fp;
	
	if (stream == 0) fp = stdout;
	else if (stream == 1) fp = stderr;
	else fp = stdout; // default to stdout if we stream is wrong SOMEHOW

	*bytes_written = fwrite(data, 1, count, fp);
	return CtBConsoleStatus_Ok;
}


CtConsoleStatus
ct_b_console_writebyte(uint32_t stream, const uint8_t byte) {

	CT_ASSERT(stream == 0 || stream == 1, "Console stream should be 0 or 1");

	FILE* fp;
	
	if (stream == 0) fp = stdout;
	else if (stream == 1) fp = stderr;
	else fp = stdout; // default to stdout if we stream is wrong SOMEHOW

	fwrite(&byte, 1, 1, fp);
	return CtBConsoleStatus_Ok;
}


CtConsoleStatus
ct_b_console_read(uint8_t* buf, uint64_t n, uint64_t* bytes_read) {
	*bytes_read = fread(buf, 1, n, stdin);

	if (*bytes_read != n) return CtBConsoleStatus_EOF;
	return CtBConsoleStatus_Ok;
}


CtConsoleStatus
ct_b_console_readbyte(uint8_t* byte) {
	uint32_t bytes_read = fread(byte, 1, 1, stdin);
	if (bytes_read != 1) return CtBConsoleStatus_EOF;
	return CtBConsoleStatus_Ok;
}


CtConsoleStatus
ct_b_console_readline(uint8_t* buf, uint64_t cap, uint64_t* bytes_read) {
	uint64_t size = 0;

	while (true) {
		if (size >= cap) {
			*bytes_read = size;
			return CtBConsoleStatus_BufOverflow;
		}

		int32_t c = getc(stdin);

		if (c == -1) {
			*bytes_read = size;
			return CtBConsoleStatus_EOF;
		}

		buf[size++] = (char) c;

		if (c == '\n') {
			*bytes_read = size;
			return CtBConsoleStatus_Ok;
		}
	}
}


// Read everything from stdin to a buffer, returns BufOverflow if there is not enough storage.
// Returns: Ok, IOError, BufOverflow error
CtConsoleStatus
ct_b_console_readall(uint8_t* buf, uint64_t cap, uint64_t* bytes_read)  {
	uint64_t size = 0;

	while (true) {
		if (size >= cap) {
			*bytes_read = size;
			return CtBConsoleStatus_BufOverflow;
		}

		int32_t c = getc(stdin);

		if (c == -1) {
			*bytes_read = size;
			return CtBConsoleStatus_EOF;
		}

		buf[size++] = (char) c;
	}

	return CtBConsoleStatus_Ok;
}


// Flushes the stdout(1) or stderr(2)
CtConsoleStatus
ct_b_console_flush(uint32_t stream) {
	CT_ASSERT(stream == 0 || stream == 1, "Console stream should be 0 or 1");

	FILE* fp;
	
	if (stream == 0) fp = stdout;
	else if (stream == 1) fp = stderr;
	else fp = stdout; // default to stdout if we stream is wrong SOMEHOW

	fflush(fp);
	return CtBConsoleStatus_Ok;
}

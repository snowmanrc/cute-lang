#ifndef CUTE_CONFIG_H
#define CUTE_CONFIG_H

#include <stdlib.h>
#include <stdint.h>

#define CT_NAME "kitten"

static const uint32_t CT_VERSION[3] = {0, 1, 0};

/* 

Cute Engine configuration options. Can customize these to change the behavior of the engine

*/


// Maximum recursive calls allowed.
#define CT_CONF_CALLSTACK_SIZE 1000

// Whether to fail on the 0x00 instruction or just to ignore it.
#define CT_CONF_FAIL_ON_NULL

// Maximum number of objects before garbage collection triggers
// TEMPORARY. Will later be replaced by a memory threshold instead
#define CT_CONF_MAX_OBJECTS_THRESHOLD 1000

// Base Domain for all errors occurring inside the engine.
#define CT_CONF_INTERNAL_ERROR_DOMAIN "Cute"

/*
Whether to run in debug mode or not.
For now, debug mode offers:
- Rich logs for each and every subsystem of the engine.
*/

// #define CT_CONF_DEBUG

#ifdef CT_CONF_DEBUG

/*
The log filter to use.
For example, if one is working on the object manager, and the rest of the logs are unneeded, the filter can be set to (DOMAIN == "objects")
*/
#define CT_CONF_LOG_FILTER(DOMAIN) (true)

/*
For logging inside the engine.
*/
#define CT_LOG(DOMAIN, ...) \
do { \
	if (CT_CONF_LOG_FILTER(DOMAIN)) {\
		fprintf(stderr, "[LOG] (%s) ", DOMAIN); \
		fprintf(stderr, __VA_ARGS__); \
	} \
} while (0)


/*
For making expected asserts. Note that this is NOT for error handling or any thing that fails due to user/compiler errors.
It exists primarily to make sure that any internal functions get the expected data.
*/
#define CT_ASSERT(COND, MSG) \
do { \
	if (!(COND)) {\
		fprintf(stderr, "[ASSERT FAILED] %s\n", MSG); \
		abort(); \
	} \
} while (0)

#else

#define CT_LOG(DOMAIN, ...) ((void)(0))

#define CT_ASSERT(COND, MSG) ((void)(0))

#endif // CT_CONF_DEBUG


#endif // CUTE_CONFIG_H
#ifndef CT_ERROR_H
#define CT_ERROR_H

/*

Definition of the error types, error raising and reporting in the Engine

*/

#include <stdint.h>
#include <stdio.h>
#include <stdbool.h>

#include "common/config.h"

typedef struct {
	bool          raised;
	char*         domain;
	char*         topic;
	char          details[256];
} CtError;


#define CT_ERROR(ERROR, DOMAIN, TOPIC, DETAILS, ...) \
ERROR.domain = DOMAIN; ERROR.topic = TOPIC; \
ct_utils_format(ERROR.details, sizeof(ERROR.details), DETAILS, __VA_ARGS__); \
ERROR.raised = true;

#define CT_COLOR_RED "\033[31m"
#define CT_COLOR_RESET "\033[0m"

static inline void
ct_error_print(CtError* err) {
	printf(CT_COLOR_RED"Error: %s/%s"CT_COLOR_RESET" %s\n", err->domain,  err->topic, err->details);
}


#endif // CT_ERROR_H
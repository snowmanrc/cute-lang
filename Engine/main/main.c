#include "core/engine.h"

int
main(int argc, char** argv) {
	CtEngine engine;
	ct_engine_init(&engine, argc, argv);
	ct_engine_run(&engine);
	return 0;
}

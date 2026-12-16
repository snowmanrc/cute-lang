#include "core/engine.h"

int
main(int argc, char** argv) {
	CtEngine engine;
	ct_engine_init(&engine, argc, argv);
	ct_engine_runctx(&engine, ct_engine_newctx(&engine, 0));
	ct_engine_end(&engine);
	return 0;
}

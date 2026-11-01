test-rust:
	bash scripts/run-tests.sh rust

test-cpp:
	bash scripts/run-tests.sh cpp

.PHONY: test-rust test-cpp

test-rust:
	bash scripts/run-tests.sh rust

test-cpp:
	bash scripts/run-tests.sh cpp

test-go:
	bash scripts/run-tests.sh go

test-node:
	bash scripts/run-tests.sh node

test-python:
	bash scripts/run-tests.sh python

.PHONY: test-rust test-cpp test-go test-node test-python

#!/usr/bin/env bash
# Build a language's solutions and compare their output with the test files.
# Usage: run-tests.sh <language> [tasks folder]
set -u
shopt -s nullglob

language=$1
root=$(cd "$(dirname "$0")/.." && pwd)
tasks=$(cd "${2:-$root/tasks}" && pwd)
limit=${CASE_TIMEOUT_SECONDS:-10}
failures=0
passes=0

build() {
    local folder=$1
    case $language in
        rust)
            (cd "$folder" && cargo build --release --offline) || return 1
            binary="$folder/target/release/$(basename "$folder")"
            ;;
        cpp)
            (cd "$folder" && mkdir -p build && g++ -O2 -std=c++20 ./*.cpp -o build/main) || return 1
            binary="$folder/build/main"
            ;;
        *)
            echo "Unknown language: $language" >&2
            return 1
            ;;
    esac
}

for folder in "$root/solutions/$language"/sol-task-*/; do
    folder=${folder%/}
    task=$(basename "$folder")
    task=${task#sol-}
    if ! build "$folder"; then
        echo "FAIL $language/$task: build failed"
        failures=$((failures + 1))
        continue
    fi
    for input in "$tasks/$task/tests"/*.in.txt; do
        expected=${input%.in.txt}.out.txt
        name=$(basename "$input" .in.txt)
        workdir=$(mktemp -d)
        actual=$workdir/.actual
        (cd "$workdir" && timeout "$limit" "$binary" <"$input" >"$actual")
        status=$?
        if [ "$status" -eq 124 ]; then
            echo "FAIL $task/$name: over the ${limit}s limit"
            failures=$((failures + 1))
        elif [ "$status" -ne 0 ]; then
            echo "FAIL $task/$name: exit code $status"
            failures=$((failures + 1))
        elif ! diff "$expected" "$actual" >"$workdir/.diff"; then
            echo "FAIL $task/$name: wrong output"
            head -n 20 "$workdir/.diff"
            failures=$((failures + 1))
        else
            passes=$((passes + 1))
        fi
        rm -rf "$workdir"
    done
done

echo "$language: $passes passed, $failures failed"
[ "$failures" -eq 0 ]

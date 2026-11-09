#!/usr/bin/env bash
# Build a language's solutions and compare their output with the test files.
# A task with a check.py is scored by `python3 check.py <input> <actual>` instead
# of diff, for tasks whose output has more than one correct answer.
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
            command=("$folder/target/release/$(basename "$folder")")
            ;;
        cpp)
            (cd "$folder" && mkdir -p build && g++ -O2 -std=c++20 ./*.cpp -o build/main) || return 1
            command=("$folder/build/main")
            ;;
        go)
            (cd "$folder" && mkdir -p build && go vet ./... && go build -race -o build/main .) || return 1
            command=(env GORACE="atexit_sleep_ms=0" "$folder/build/main")
            ;;
        node)
            [ -f "$folder/main.js" ] || { echo "Missing $folder/main.js" >&2; return 1; }
            command=(node "$folder/main.js")
            ;;
        python)
            [ -f "$folder/main.py" ] || { echo "Missing $folder/main.py" >&2; return 1; }
            command=(python3 "$folder/main.py")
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
        checker=$tasks/$task/check.py
        name=$(basename "$input" .in.txt)
        workdir=$(mktemp -d)
        actual=$workdir/.actual
        (cd "$workdir" && timeout "$limit" "${command[@]}" <"$input" >"$actual")
        status=$?
        if [ "$status" -eq 124 ]; then
            echo "FAIL $task/$name: over the ${limit}s limit"
            failures=$((failures + 1))
        elif [ "$status" -ne 0 ]; then
            echo "FAIL $task/$name: exit code $status"
            failures=$((failures + 1))
        elif [ -f "$checker" ]; then
            if python3 "$checker" "$input" "$actual" >"$workdir/.diff" 2>&1; then
                passes=$((passes + 1))
            else
                echo "FAIL $task/$name: rejected by check.py"
                head -n 20 "$workdir/.diff"
                failures=$((failures + 1))
            fi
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

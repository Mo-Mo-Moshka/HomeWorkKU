#!/bin/sh
# По одной ошибке на файл.
cd "$(dirname "$0")/.." || exit 1
for file in examples/errors/*.conf; do
    echo "===== $file"
    python3 -m src.main -o output/error.yaml < "$file"
done

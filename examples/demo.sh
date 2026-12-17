#!/bin/sh
# Примеры конфигураций: перевод в YAML и показ результата.
cd "$(dirname "$0")/.." || exit 1
for file in examples/*.conf; do
    name=$(basename "$file" .conf)
    echo "===== $file"
    python3 -m src.main -o "output/$name.yaml" < "$file"
    cat "output/$name.yaml"
done

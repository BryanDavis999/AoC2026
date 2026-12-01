#!/bin/bash

last=$(find . -maxdepth 1 -type d -name '[0-9]*' -exec basename {} \; | grep -E '^[0-9]+$' | sort -n | tail -1)
next=$((last + 1))

mkdir "$next"
cd "$next" || exit

cat > "$next.py" <<'EOF'
from pathlib import Path

text = Path("input.txt").read_text().splitlines()
print(text)
EOF

printf "Rise and shine!\nTime for day $next!" > input.txt

python3 "$next.py"

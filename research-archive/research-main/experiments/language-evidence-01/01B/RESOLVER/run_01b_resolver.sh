#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH
export ALVA_MAX_AST_NODES=5000000

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01b
L="$R/alva-jsv/resolver"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsv01bresolver"

[modules]
"jsv.resolver" = "src/main.alva"
EOF

echo "=== 1. generate main.alva ==="
python3 "$R/build_01b_resolver_main.py"

echo "=== 2. project check ==="
cd "$L"
"$A" project check alva.toml 2>&1 | tail -8

echo "=== 3. project build ==="
"$A" project build alva.toml --out-dir out 2>&1 | tail -8

BIN=$(find out -type f -name 'jsv01bresolver' 2>/dev/null | head -1)
if [ -z "$BIN" ]; then
  BIN=$(find out -type f ! -name '*.json' ! -name '*.txt' ! -name '*.d' 2>/dev/null | head -1)
fi
echo "=== 4. run ($BIN) ==="
"$BIN" > RESOLVER-RUN.log 2>&1
echo "run lines: $(wc -l < RESOLVER-RUN.log)"
cat RESOLVER-RUN.log

echo "=== 5. summarize ==="
python3 "$R/summarize_01b_resolver.py"

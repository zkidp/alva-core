#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH
# harness knob (same as L2/L3): generated fixtures exceed default AST-node guard
export ALVA_MAX_AST_NODES=5000000

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01a
L="$R/alva-jsv/l4b"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsvl4b"

[modules]
"jsv.l4b" = "src/main.alva"
EOF

echo "=== 0. manifest + registry + loader ==="
python3 "$R/build_jsv_l4b_registry.py"
python3 "$R/build_jsv_l4b_manifest.py"
python3 "$R/jsv_l4b_loader.py"

echo "=== 1. generate fixtures ==="
python3 "$R/build_jsv_l4b_alva.py"

echo "=== 2. transport round-trip audit (T5/T6, cases + registry) ==="
python3 "$R/audit_jsv_l4b_transport.py"

echo "=== 3. project check ==="
cd "$L"
"$A" project check alva.toml 2>&1 | tail -3

echo "=== 4. project build ==="
"$A" project build alva.toml --out-dir out 2>&1 | tail -3

BIN=$(find out -type f -name 'jsvl4b' 2>/dev/null | head -1)
echo "=== 5. run ==="
"$BIN" > JSV-L4B-RUN.log 2>&1
echo "run lines: $(wc -l < JSV-L4B-RUN.log)"
head -3 JSV-L4B-RUN.log
tail -3 JSV-L4B-RUN.log

echo "=== 6. classify + report ==="
python3 "$R/summarize_jsv_l4b.py"

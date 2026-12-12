#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH
# harness knob (documented in L2 friction log): generated fixtures exceed the
# default 100k AST-node guard; language semantics untouched
export ALVA_MAX_AST_NODES=2000000

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01a
L="$R/alva-jsv/l3"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsvl3"

[modules]
"jsv.l3" = "src/main.alva"
EOF

echo "=== 0. manifest + loader ==="
python3 "$R/build_jsv_l3_manifest.py"
python3 "$R/jsv_l3_loader.py"

echo "=== 1. generate fixtures ==="
python3 "$R/build_jsv_l3_alva.py"

echo "=== 2. transport round-trip audit (T5/T6) ==="
python3 "$R/audit_jsv_l3_transport.py"

echo "=== 3. project check ==="
cd "$L"
"$A" project check alva.toml 2>&1 | tail -3

echo "=== 4. project build ==="
"$A" project build alva.toml --out-dir out 2>&1 | tail -3

BIN=$(find out -type f -name 'jsvl3' 2>/dev/null | head -1)
echo "=== 5. run ==="
"$BIN" > JSV-L3-RUN.log 2>&1
echo "run lines: $(wc -l < JSV-L3-RUN.log)"
head -3 JSV-L3-RUN.log
tail -3 JSV-L3-RUN.log

echo "=== 6. classify + report ==="
python3 "$R/summarize_jsv_l3.py"

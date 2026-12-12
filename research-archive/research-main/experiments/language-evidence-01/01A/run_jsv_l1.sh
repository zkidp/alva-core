#!/usr/bin/env bash
set -uo pipefail
export PATH=/home/ubuntu/.cargo/bin:$PATH

A=/home/ubuntu/replay/bins/alva-v0.14.1-rfc0008
R=/home/ubuntu/replay/language-evidence-01a
L="$R/alva-jsv/l1"
mkdir -p "$L/src"
cat > "$L/alva.toml" <<'EOF'
[project]
name = "jsvl1"

[modules]
"jsv.l1" = "src/main.alva"
EOF

echo "=== 1. generate fixtures ==="
python3 "$R/build_jsv_l1_alva.py"

echo "=== 2. transport round-trip audit (T5/T6) ==="
python3 "$R/audit_jsv_l1_transport.py"

echo "=== 3. project check ==="
cd "$L"
"$A" project check alva.toml 2>&1 | tail -3

echo "=== 4. project build ==="
"$A" project build alva.toml --out-dir out 2>&1 | tail -3

BIN=$(find out -type f -name 'jsvl1' 2>/dev/null | head -1)
echo "=== 5. run ==="
"$BIN" > JSV-L1-RUN.log 2>&1
echo "run lines: $(wc -l < JSV-L1-RUN.log)"
head -3 JSV-L1-RUN.log
tail -3 JSV-L1-RUN.log

echo "=== 6. classify + report ==="
python3 "$R/summarize_jsv_l1.py"

#!/usr/bin/env bash
set -uo pipefail
cd /home/ubuntu/replay/language-evidence-01b/alva-jsv || exit 1
for w in resolver policy event; do
  b=$(find "$w/out" -type f -executable -name 'jsv01b*' | head -1)
  if [ -z "$b" ]; then
    echo "$w: binary not found"; exit 1
  fi
  "$b" > "$w/REPLAY2.log" 2>&1
  "$b" > "$w/REPLAY3.log" 2>&1
  if cmp -s "$w/RESOLVER-RUN.log" "$w/REPLAY2.log"; then :; fi
  if cmp -s "$w/POLICY-RUN.log" "$w/REPLAY2.log"; then :; fi
  if cmp -s "$w/EVENT-RUN.log" "$w/REPLAY2.log"; then :; fi
done
echo "== resolver =="
diff resolver/RESOLVER-RUN.log resolver/REPLAY2.log > /dev/null && echo "run1==run2 IDENTICAL" || echo "DIFF run1/run2"
diff resolver/REPLAY2.log resolver/REPLAY3.log > /dev/null && echo "run2==run3 IDENTICAL" || echo "DIFF run2/run3"
echo "== policy =="
diff policy/POLICY-RUN.log policy/REPLAY2.log > /dev/null && echo "run1==run2 IDENTICAL" || echo "DIFF run1/run2"
diff policy/REPLAY2.log policy/REPLAY3.log > /dev/null && echo "run2==run3 IDENTICAL" || echo "DIFF run2/run3"
echo "== event =="
diff event/EVENT-RUN.log event/REPLAY2.log > /dev/null && echo "run1==run2 IDENTICAL" || echo "DIFF run1/run2"
diff event/REPLAY2.log event/REPLAY3.log > /dev/null && echo "run2==run3 IDENTICAL" || echo "DIFF run2/run3"
echo "== sha256 =="
sha256sum resolver/RESOLVER-RUN.log resolver/REPLAY2.log resolver/REPLAY3.log \
          policy/POLICY-RUN.log policy/REPLAY2.log policy/REPLAY3.log \
          event/EVENT-RUN.log event/REPLAY2.log event/REPLAY3.log

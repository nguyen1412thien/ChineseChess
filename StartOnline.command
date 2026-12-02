#!/bin/bash
set -eu

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
SHARE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/xiangqi-share.XXXXXXXX")"
SERVER_PID=''
TUNNEL_PID=''

cleanup() {
  for pid in "$TUNNEL_PID" "$SERVER_PID"; do
    if [ -n "$pid" ]; then
      kill "$pid" 2>/dev/null || true
      wait "$pid" 2>/dev/null || true
    fi
  done
  rm -r -- "$SHARE_DIR"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

wait_for_value() {
  local pid="$1" logfile="$2" pattern="$3" value attempt
  for ((attempt = 0; attempt < 30; attempt++)); do
    value="$(sed -nE "$pattern" "$logfile" | head -n 1)"
    if [ -n "$value" ]; then
      printf '%s\n' "$value"
      return
    fi
    kill -0 "$pid" 2>/dev/null || break
    sleep 1
  done
  cat "$logfile" >&2
  return 1
}

echo "Đang khởi động bản Cờ Tướng online với dữ liệu lưu riêng…"
cp -R "$PROJECT_DIR/server" "$PROJECT_DIR/web" "$SHARE_DIR/"
python3 -u - "$SHARE_DIR/server" >"$SHARE_DIR/server.log" 2>&1 <<'PY' &
import sys

sys.path.insert(0, sys.argv[1])
from server import ThreadingHTTPServer, XiangqiHandler

with ThreadingHTTPServer(("127.0.0.1", 0), XiangqiHandler) as server:
    print(server.server_port, flush=True)
    server.serve_forever()
PY
SERVER_PID=$!
if ! SERVER_PORT="$(wait_for_value "$SERVER_PID" "$SHARE_DIR/server.log" 's/^([0-9]+)$/\1/p')"; then
  echo "Không khởi động được server Cờ Tướng." >&2
  exit 1
fi

echo "Đang tạo link HTTPS qua localhost.run…"
ssh -nT -o StrictHostKeyChecking=accept-new -o ExitOnForwardFailure=yes \
  -o BatchMode=yes -o ConnectTimeout=10 -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 -R "80:127.0.0.1:$SERVER_PORT" \
  nokey@localhost.run -- --output json >"$SHARE_DIR/tunnel.log" 2>&1 &
TUNNEL_PID=$!
if ! PUBLIC_HOST="$(wait_for_value "$TUNNEL_PID" "$SHARE_DIR/tunnel.log" 's/.*"address":"([[:alnum:].-]+)".*/\1/p')"; then
  echo "Không tạo được link HTTPS. Hãy kiểm tra kết nối mạng rồi mở lại file." >&2
  exit 1
fi

PUBLIC_URL="https://$PUBLIC_HOST/"
printf '\nLink chơi online: %s\n' "$PUBLIC_URL"
echo "Chọn PvP → Tạo phòng, rồi gửi link phòng hoặc mã QR cho bạn bè."
echo "Giữ cửa sổ này mở khi chơi. Nhấn Ctrl+C để dừng."
open "$PUBLIC_URL" || echo "Bạn có thể sao chép link ở trên vào trình duyệt."
if ! wait "$TUNNEL_PID"; then
  echo "Kết nối chia sẻ đã ngắt. Mở lại file để tạo link mới." >&2
  exit 1
fi

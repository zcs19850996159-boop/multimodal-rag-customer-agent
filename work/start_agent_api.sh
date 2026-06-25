#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

REQUESTED_HOST="${HOST:-}"
REQUESTED_PORT="${PORT:-}"

if [ -f ".env" ]; then
  set -a
  # shellcheck disable=SC1091
  . ".env"
  set +a
fi

if [ -n "$REQUESTED_HOST" ]; then
  HOST="$REQUESTED_HOST"
fi
if [ -n "$REQUESTED_PORT" ]; then
  PORT="$REQUESTED_PORT"
fi

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8765}"
PYTHON_BIN="${PYTHON_BIN:-/root/miniconda3/bin/python}"

mkdir -p outputs/rag_agent

if [ -f "outputs/rag_agent/agent_api_${PORT}.pid" ]; then
  OLD_PID="$(cat "outputs/rag_agent/agent_api_${PORT}.pid" || true)"
  if [ -n "${OLD_PID}" ] && kill -0 "${OLD_PID}" 2>/dev/null; then
    kill "${OLD_PID}" || true
    sleep 2
  fi
fi

export PYTHONUNBUFFERED=1
export PYTHONDONTWRITEBYTECODE=1
export DEEPSEEK_TEMPERATURE="${DEEPSEEK_TEMPERATURE:-0.1}"
export API_USE_LLM_SELECTOR="${API_USE_LLM_SELECTOR:-1}"

nohup "$PYTHON_BIN" work/agent_api.py --host "$HOST" --port "$PORT" \
  > "outputs/rag_agent/agent_api_${PORT}.out.log" \
  2> "outputs/rag_agent/agent_api_${PORT}.err.log" &

echo "$!" > "outputs/rag_agent/agent_api_${PORT}.pid"
echo "Customer agent API started on ${HOST}:${PORT}, pid=$(cat "outputs/rag_agent/agent_api_${PORT}.pid")"

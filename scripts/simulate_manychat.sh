#!/usr/bin/env bash
# Simula un POST de ManyChat al webhook. Útil para smoke test local.
#
# Uso:
#   bash scripts/simulate_manychat.sh "Hola, llevo años con ansiedad"
#   SUBSCRIBER_ID=sub_test bash scripts/simulate_manychat.sh "Es caro"
#
# Variables de entorno opcionales:
#   URL=http://localhost:8000/webhook/manychat
#   SECRET=tu-webhook-secret (default lee .env)
#   SUBSCRIBER_ID=sub_demo
#   FIRST_NAME=Demo
#   PHONE=+34611222333

set -euo pipefail

URL="${URL:-http://localhost:8000/webhook/manychat}"
SUBSCRIBER_ID="${SUBSCRIBER_ID:-sub_demo}"
FIRST_NAME="${FIRST_NAME:-Demo}"
PHONE="${PHONE:-+34611222333}"
MESSAGE="${1:-Hola, vi el libro de Lara y quiero saber más}"

if [[ -z "${SECRET:-}" ]]; then
    if [[ -f .env ]]; then
        SECRET=$(grep -E '^WEBHOOK_SECRET=' .env | cut -d= -f2- || true)
    fi
fi

if [[ -z "${SECRET:-}" ]]; then
    echo "ERROR: define SECRET en env o agrega WEBHOOK_SECRET en .env" >&2
    exit 1
fi

PAYLOAD=$(cat <<JSON
{
  "subscriber_id": "${SUBSCRIBER_ID}",
  "first_name": "${FIRST_NAME}",
  "whatsapp_phone": "${PHONE}",
  "last_input_text": "${MESSAGE}",
  "entry_channel": "whatsapp"
}
JSON
)

echo "→ POST ${URL}"
echo "  subscriber_id: ${SUBSCRIBER_ID}"
echo "  mensaje: ${MESSAGE}"
echo

curl -sS -X POST "${URL}" \
    -H "Content-Type: application/json" \
    -H "X-Webhook-Secret: ${SECRET}" \
    -d "${PAYLOAD}" | python3 -m json.tool

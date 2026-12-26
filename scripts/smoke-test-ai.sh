#!/usr/bin/env bash

set -euo pipefail

API_BASE_URL="${API_BASE_URL:-http://localhost:8000}"

echo "Checking backend health..."

curl -fsS --max-time 10 \
  "$API_BASE_URL/health" > /dev/null

echo "Checking backend readiness..."

curl -fsS --max-time 10 \
  "$API_BASE_URL/ready" > /dev/null

echo "Checking AI endpoint registration..."

curl -fsS --max-time 10 \
  "$API_BASE_URL/openapi.json" | python3 -c '
import json
import sys

schema = json.load(sys.stdin)

assert "post" in schema["paths"]["/api/v1/ai/chat"]

print("AI chat endpoint is registered.")
'

echo "Checking AI request validation..."

response_file="$(mktemp)"

trap 'rm -f "$response_file"' EXIT

status_code=$(curl -sS \
  --max-time 10 \
  -o "$response_file" \
  -w "%{http_code}" \
  -X POST "$API_BASE_URL/api/v1/ai/chat" \
  -H "Content-Type: application/json" \
  -d '{"message":""}')

if [ "$status_code" != "422" ]; then
  echo "Expected HTTP 422, got $status_code"
  exit 1
fi

echo "AI request validation passed."

echo "All AI smoke tests passed."
#!/usr/bin/env bash

set -euo pipefail

API_URL="${API_URL:-http://localhost:8000}"

echo "Running StudyMatch smoke tests..."

check_endpoint() {
    local endpoint="$1"

    echo "Checking ${endpoint}..."

    curl \
        --fail \
        --silent \
        --show-error \
        --max-time 10 \
        "${API_URL}${endpoint}" \
        > /dev/null

    echo "PASS: ${endpoint}"
}

check_endpoint "/health"
check_endpoint "/ready"
check_endpoint "/api/v1/programs"
check_endpoint "/api/v1/universities"

echo "All smoke tests passed."
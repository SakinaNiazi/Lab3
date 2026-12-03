#!/usr/bin/env bash

TARGET="${1:?Usage: ./security-gate.sh <project-folder>}"
TARGET="$(realpath "$TARGET")"
ROOT="$(cd "$(dirname "$0")" && pwd)"
RULES="$ROOT/rules/uge-python.yml"
OUT="$ROOT/gate-reports/$(basename "$TARGET")"

mkdir -p "$OUT"

echo "=================================="
echo " Security scan: $TARGET"
echo "=================================="

echo "[1/4] Gitleaks: Git history"
gitleaks detect --source "$TARGET" --log-opts="--all" \
  --redact --report-format json --report-path "$OUT/gitleaks.json"
echo "Gitleaks exit code: $?"

echo "[2/4] Semgrep: custom and public rules"
semgrep scan --config "$RULES" --config p/security-audit \
  --error --json --output "$OUT/semgrep.json" "$TARGET"
echo "Semgrep exit code: $?"

echo "[3/4] pip-audit: dependencies"
pip-audit -r "$TARGET/requirements.txt" \
  --format json --output "$OUT/pip-audit.json"
echo "pip-audit exit code: $?"

echo "[4/4] Checkov: Dockerfile"
checkov -f "$TARGET/Dockerfile" --framework dockerfile \
  -o json > "$OUT/checkov-docker.json"
echo "Dockerfile Checkov exit code: $?"

echo "[4/4] Checkov: Kubernetes"
checkov -d "$TARGET/k8s" --framework kubernetes \
  -o json > "$OUT/checkov-k8s.json"
echo "Kubernetes Checkov exit code: $?"

echo "=================================="
echo "Reports saved in: $OUT"
echo "=================================="

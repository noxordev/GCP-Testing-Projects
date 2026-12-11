#!/usr/bin/env bash
set -euo pipefail

DEFAULT_PROJECT_ID="project-4e240f09-8cc7-448b-98a"
PROJECT_ID="${1-${PROJECT_ID:-$DEFAULT_PROJECT_ID}}"

if [[ -z "$PROJECT_ID" ]]; then
  echo "Error: PROJECT_ID cannot be empty." >&2
  exit 2
fi

RULE_NAME="allow-ssh-custom"
NETWORK_NAME="custom-network"
SSH_PORT_RULE="tcp:22"
SOURCE_RANGES="0.0.0.0/0"
TARGET_TAG="web-server"

# Evita fallar si la regla de firewall ya existe al reejecutar el script.
if ! gcloud compute firewall-rules describe "$RULE_NAME" --project="$PROJECT_ID" >/dev/null 2>&1; then
  gcloud compute firewall-rules create "$RULE_NAME" \
    --project="$PROJECT_ID" \
    --direction=INGRESS \
    --network="$NETWORK_NAME" \
    --action=ALLOW \
    --rules="$SSH_PORT_RULE" \
    --source-ranges="$SOURCE_RANGES" \
    --target-tags="$TARGET_TAG"
fi

#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="project-4e240f09-8cc7-448b-98a"

gcloud compute firewall-rules create allow-ssh-custom \
  --project="$PROJECT_ID" \
  --direction=INGRESS \
  --network=custom-network \
  --action=ALLOW \
  --rules=tcp:22 \
  --source-ranges=0.0.0.0/0 \
  --target-tags=web-server
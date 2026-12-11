#!/usr/bin/env bash
set -euo pipefail

DEFAULT_PROJECT_ID="project-4e240f09-8cc7-448b-98a"
PROJECT_ID="${1-${PROJECT_ID:-$DEFAULT_PROJECT_ID}}"

if [[ -z "$PROJECT_ID" ]]; then
  echo "Error: PROJECT_ID cannot be empty." >&2
  exit 2
fi

SA_NAME="dev-deployer"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# Evita fallar si la Service Account ya existe al reejecutar el script.
if ! gcloud iam service-accounts describe "$SA_EMAIL" --project="$PROJECT_ID" >/dev/null 2>&1; then
  gcloud iam service-accounts create "$SA_NAME" \
    --project="$PROJECT_ID" \
    --display-name="Deployer SA"
fi

ROLES=(
  "roles/compute.viewer"
  "roles/storage.objectViewer"
)

for role in "${ROLES[@]}"; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="$role"
done

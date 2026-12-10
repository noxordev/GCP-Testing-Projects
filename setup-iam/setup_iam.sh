#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="project-4e240f09-8cc7-448b-98a"
SA_NAME="dev-deployer"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# Crear la Service Account
if ! gcloud iam service-accounts describe "$SA_EMAIL" --project="$PROJECT_ID" >/dev/null 2>&1; then
  gcloud iam service-accounts create "$SA_NAME" \
    --project="$PROJECT_ID" \
    --display-name="Deployer SA"
fi

# Asignar roles
ROLES=(
  "roles/compute.viewer"
  "roles/storage.objectViewer"
)

for role in "${ROLES[@]}"; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="$role"
done
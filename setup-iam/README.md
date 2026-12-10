# Lab 02 — Service Accounts & IAM (`gcloud`)

## Objective
Create a dedicated Service Account (`dev-deployer`) and grant it least-privilege read-only IAM roles at the project level using `gcloud`.

## What `setup_iam.sh` Does
1. Checks whether `dev-deployer@<PROJECT_ID>.iam.gserviceaccount.com` already exists (`gcloud iam service-accounts describe`), creating it only if missing so the script is safe to re-run.
2. Assigns the following predefined IAM roles via `gcloud projects add-iam-policy-binding`:
   * `roles/compute.viewer` — Read-only access to Compute Engine resources.
   * `roles/storage.objectViewer` — Read-only access to Cloud Storage objects.

> **Least-Privilege Note:** Although the account is named `dev-deployer` (following the exercise naming), it intentionally starts with read-only permissions. When deploying resources in later stages, grant only the specific write roles required rather than broad `Editor`/`Owner` roles, and prefer **Service Account Impersonation** (`--impersonate-service-account`) over downloading static JSON key files.

## Prerequisites
* Authenticated `gcloud` session (`gcloud auth login`)
* `iam.googleapis.com` enabled on the target project:
  ```bash
  gcloud services enable iam.googleapis.com --project=YOUR_PROJECT_ID
  ```
* Update `PROJECT_ID` inside [setup_iam.sh](./setup_iam.sh) to match your GCP project before running.

## Usage
From the repository root:

* **Linux / macOS / Windows Git Bash:**
  ```bash
  bash setup-iam/setup_iam.sh
  ```
* **Windows PowerShell (invoking Git Bash so your Windows `gcloud` credentials are used):**
  ```powershell
  & "C:\Program Files\Git\bin\bash.exe" ./setup-iam/setup_iam.sh
  ```

## Validation
Verify that the Service Account exists and inspect its project-level IAM bindings:
```bash
gcloud iam service-accounts list --project=YOUR_PROJECT_ID

gcloud projects get-iam-policy YOUR_PROJECT_ID \
  --flatten="bindings[].members" \
  --filter="bindings.members:serviceAccount:dev-deployer@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --format="table(bindings.role)"
```

## Cleanup
Remove the IAM bindings and delete the Service Account if no longer needed:
```bash
gcloud projects remove-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:dev-deployer@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/compute.viewer"

gcloud projects remove-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:dev-deployer@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/storage.objectViewer"

gcloud iam service-accounts delete \
  dev-deployer@YOUR_PROJECT_ID.iam.gserviceaccount.com \
  --project=YOUR_PROJECT_ID
```

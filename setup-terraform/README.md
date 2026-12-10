# Lab 01 — Terraform Setup & GCP API Enablement

## Objective
Initialize Terraform with the `google` provider and enable the core Google Cloud APIs required by downstream compute, Kubernetes, and resource-management labs.

## What `main.tf` Configures
* **Provider:** `google` configured for region `us-central1` and parameterized via `var.project_id`.
* **Resources:** `google_project_service.apis` enables:
  * `compute.googleapis.com` (Compute Engine)
  * `container.googleapis.com` (Google Kubernetes Engine)
  * `cloudresourcemanager.googleapis.com` (Cloud Resource Manager)
* **`disable_on_destroy = false`:** Prevents `terraform destroy` from disabling shared project APIs prematurely when tearing down other resources.

## Usage

1. Authenticate Application Default Credentials (ADC) for Terraform:
   ```bash
   gcloud auth application-default login
   ```

2. Initialize the provider and modules:
   ```bash
   cd setup-terraform
   terraform init
   ```

3. Preview and apply changes using your own GCP Project ID:
   ```bash
   terraform plan -var="project_id=YOUR_PROJECT_ID"
   terraform apply -var="project_id=YOUR_PROJECT_ID"
   ```

## Validation
Confirm that the APIs are enabled in your project:
```bash
gcloud services list --enabled \
  --project=YOUR_PROJECT_ID \
  --filter="config.name:(compute.googleapis.com OR container.googleapis.com OR cloudresourcemanager.googleapis.com)"
```

## Cleanup
```bash
terraform destroy -var="project_id=YOUR_PROJECT_ID"
```
*(Note: Because `disable_on_destroy = false` is set, Terraform removes the resources from state without disabling the APIs on the GCP project.)*

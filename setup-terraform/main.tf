provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_project_service" "apis" {
  for_each = toset([
    "compute.googleapis.com",
    "container.googleapis.com",
    "cloudresourcemanager.googleapis.com",
  ])
  service = each.key

  # Evita deshabilitar APIs compartidas al destruir recursos del laboratorio.
  disable_on_destroy = false
}

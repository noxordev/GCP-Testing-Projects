variable "project_id" {
  default = "project-4e240f09-8cc7-448b-98a"
}

provider "google" {
  project = var.project_id
  region  = "us-central1"
}

resource "google_project_service" "apis" {
  for_each           = toset(["compute.googleapis.com", "container.googleapis.com", "cloudresourcemanager.googleapis.com"])
  service            = each.key
  disable_on_destroy = false
}
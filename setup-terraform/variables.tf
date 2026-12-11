variable "project_id" {
  description = "Target GCP project ID."
  type        = string
  default     = "project-4e240f09-8cc7-448b-98a"
}

variable "region" {
  description = "Default GCP region for provider and US lab subnet."
  type        = string
  default     = "us-central1"
}

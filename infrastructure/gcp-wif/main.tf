terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

variable "project_id" {
  type = string
}
variable "project_number" {
  type = string
}
variable "github_owner_id" {
  type = string
}
variable "github_repository_id" {
  type = string
}
variable "github_repository" {
  type = string
}
variable "approved_bucket" {
  type = string
}

provider "google" {
  project = var.project_id
}

resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "husky-grc-sandbox"
  display_name              = "Husky GRC sandbox"
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-actions"
  attribute_mapping = {
    "google.subject"          = "assertion.sub"
    "attribute.repository_id" = "assertion.repository_id"
  }
  attribute_condition = "assertion.repository_owner_id == '${var.github_owner_id}' && assertion.repository_id == '${var.github_repository_id}' && assertion.ref == 'refs/heads/main' && assertion.event_name == 'workflow_dispatch' && assertion.sub == 'repo:${var.github_repository}:environment:gcp-sandbox' && assertion.workflow_ref == '${var.github_repository}/.github/workflows/gcp-evidence.yml@refs/heads/main'"
  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "evidence" {
  account_id   = "husky-grc-evidence"
  display_name = "Read-only GRC evidence"
}

resource "google_service_account_iam_member" "federation" {
  service_account_id = google_service_account.evidence.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/${google_iam_workload_identity_pool.github.workload_identity_pool_id}/attribute.repository_id/${var.github_repository_id}"
}

resource "google_project_iam_custom_role" "bucket_metadata" {
  role_id     = "huskyGrcBucketMetadata"
  title       = "GRC scoped bucket metadata"
  permissions = ["storage.buckets.get", "storage.buckets.getIamPolicy"]
}

resource "google_storage_bucket_iam_member" "metadata" {
  bucket = var.approved_bucket
  role   = google_project_iam_custom_role.bucket_metadata.name
  member = "serviceAccount:${google_service_account.evidence.email}"
}

resource "google_project_iam_custom_role" "vertex_metadata" {
  role_id     = "huskyGrcVertexMetadata"
  title       = "GRC Vertex registry listing"
  permissions = ["aiplatform.models.list"]
}

resource "google_project_iam_member" "vertex_metadata" {
  project = var.project_id
  role    = google_project_iam_custom_role.vertex_metadata.name
  member  = "serviceAccount:${google_service_account.evidence.email}"
}

output "provider_name" {
  value = google_iam_workload_identity_pool_provider.github.name
}

output "service_account_email" {
  value = google_service_account.evidence.email
}

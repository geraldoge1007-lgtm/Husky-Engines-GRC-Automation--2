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
variable "bucket_name" {
  type = string
}
variable "location" {
  type = string
}
variable "kms_key_name" {
  type = string
}

provider "google" {
  project = var.project_id
}

resource "google_storage_bucket" "content" {
  name                        = var.bucket_name
  location                    = var.location
  force_destroy               = false
  public_access_prevention    = "enforced"
  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }
  encryption {
    default_kms_key_name = var.kms_key_name
  }
  lifecycle {
    prevent_destroy = true
  }
}

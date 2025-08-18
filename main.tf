provider "google" {
  project = "uae-lev-mmm-acc"
  region  = "asia-south1"
}

# 1. Establish the connection to the source provider (GitHub)
resource "google_cloudbuildv2_connection" "my_github_connection" {
  name     = "lev-github-connection"
  location = "asia-south1"

  github_config {
    # The App must be installed in the GitHub organization.
    # The installation will be handled in the next step.
  }
}
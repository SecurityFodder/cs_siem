# CI/CD Pipeline

Our pipeline is built on Jenkins and orchestrates the lifecycle of a detection rule.

## Stages

### 1. Validation
Every commit triggers a validation suite:
*   **Schema Check**: Ensures required fields (`unique_id`, `name`) exist.
*   **Logic Check**: Verifies UUID format and Severity ranges.
*   **Script**: `tools/validate_rules.py`

### 2. Synchronization
We specific credentials for environments:
*   **Pre-Prod**: Deploys to the test tenant on merge to `develop` (or PR).
*   **Production**: Deploys to the prod tenant on merge to `main`.
*   **Tool**: Ansible Playbook (`ansible/playbook.yml`)

### 3. Documentation
*   This site is auto-generated!
*   Script `tools/generate_docs.py` parses YAML files and builds the `Detections` section.

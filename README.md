# Detection as Code - CrowdStrike Falcon

This repository contains the **Detection as Code** pipeline for managing CrowdStrike Falcon Next-Gen SIEM correlation rules. It allows our security engineering team to manage detections using Git, enabling version control, peer review, and automated testing.

## 🚀 Getting Started

### Prerequisites
*   **Git**
*   **Docker Desktop** (Required for local testing on Windows)
*   **PowerShell 5.1+** (For rule creation helper)

### Directory Layout
*   `rules/` - **Source of Truth**. All detection logic lives here in YAML format.
*   `tools/` - Helper scripts for developers and CI/CD.
    *   `new_rule.ps1` - Scaffolds a new rule with a Unique ID.
    *   `validate_rules.py` - Unit testing framework for rules.
*   `ansible/` - Logic for synchronizing rules to the Falcon API.
*   `tests/` - Attack simulation scripts (triggers).

---

## 🛠️ Developer Workflow

### 1. Create a New Detection
Don't verify UUIDs manually. Use the helper script:
```powershell
.\tools\new_rule.ps1 -Name "My New Detection"
```
This creates `rules/my_new_detection.yaml` with a generated UUID.

### 2. Edit the Rule
Open the YAML file and define your logic (Tactic, Technique, Search Query).
*   **Unique ID**: Do NOT change this. It ties the rule to the API object.
*   **Name**: You can rename this freely; the ID ensures it updates the existing rule.

### 3. Validate Locally
Before pushing, run the validation suite to catch schema or logic errors.
**Using Docker:**
```powershell
docker-compose run --rm ansible python tools/validate_rules.py
```

### 4. Create a Pull Request
Push your branch. The **Jenkins Pipeline** will automatically:
1.  **Validate**: Run unit tests.
2.  **Deploy**: Sync to the Pre-Production tenant.

---

## ⚙️ CI/CD Pipeline (Jenkins)

The pipeline is defined in `Jenkinsfile` and handles the lifecycle of detections.

### Stages
1.  **Validation**: Strict schema and logic checks.
2.  **Deploy Pre-Prod**: Deploys to the Dev/Test environment.
3.  **Deploy Prod**: Deploys to Production (manual approval recommended in future).

---

## 📖 Architecture Note: Unique IDs
We use a **UUID-based identity** system.
*   **Local**: `unique_id` field in YAML.
*   **Remote**: Stored in the Rule `comment` as `[ID:uuid-string]`.

This allows us to rename rules, fix typos, and organize files without creating duplicate rules or losing hit history in the console.

## 🆘 Support
Contact the Security Engineering team for access or issues.

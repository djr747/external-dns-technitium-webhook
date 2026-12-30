# CI/CD and Security Overview

This project implements enterprise-grade CI/CD pipelines with comprehensive security scanning, automated testing, and CVE remediation through GitHub Actions workflows.

## Workflow Summary

| Workflow | File | Triggers | Purpose |
| ---------- | ------ | ---------- | --------- |
| CI | `.github/workflows/ci.yml` | Push to any branch without an open PR; PR to any branch | Lints (Ruff), type-checks (mypy, pyright), runs tests with coverage validation (95% minimum), uploads coverage to Codecov, builds multi-arch Docker images for commit, validates `pylock.toml` is in sync with `pyproject.toml`, and validates release inputs on pull requests targeting `main` that change the version |
| Security Scanning | `.github/workflows/security.yml` | Daily at midnight UTC, PRs, pushes to non-`main` branches without an open PR, and manual | Checks Python code and dependencies, and gates PR images |
| Scheduled Security Rebuild | `.github/workflows/scheduled-rebuild.yml` | Daily at 02:00 UTC on `main`; manual on `main` or `develop` | Builds and scans an isolated multi-architecture candidate, uses Copa to apply available Debian package updates, and rescans if Copa patches the image. The Kind integration suite runs before promotion of mutable tags on `main`. |
| Release | `.github/workflows/release.yml` | Push to `main` that changes `pyproject.toml`; manual | Validates the requested version, creates the Git tag and GitHub release, builds multi-platform Docker images, publishes to GHCR, generates an SBOM, and signs the image |

## Security Scanning Strategy

The project employs **multi-layer security scanning** for defense-in-depth:

### Active Security Tools

1. **Ruff** (CI) - Fast Python linter with security-aware rules (format, lint, unused imports)
2. **mypy & pyright** (CI) - Strict static type checking to catch type-related bugs
3. **CodeQL** (Security.yml) - Semantic code analysis for security vulnerabilities in Python
4. **Snyk** - Container image and Python dependency scanning
5. **SonarCloud** (CI) - Code quality and security-hotspot analysis; runs on `main` pushes and decorates same-repo pull requests
6. **Docker build provenance** (CI & Release) - SBOM and attestation generation with build signatures

### Code & Supply Chain Security

- **CodeQL** - GitHub's semantic analysis tool for security vulnerabilities
- **Snyk scanning** - Snyk scans the built PR image by tag and emits JSON for the gate and SARIF for run artifacts. Syft generates the SBOM from the same image and uploads it before the gate runs, so SBOM artifacts survive a failing vulnerability gate. On `main`, the security rebuild handles the container scan.
- **Snyk gate policy** - PR and rebuild gates block high or critical findings with a published fix. The release gate blocks any high or critical finding.
- **Nightly remediation gate** - The rebuild reuses the candidate's Snyk reports when there are no package updates. When Copa patches the candidate, Snyk rescans both architectures. Both final architecture reports must contain a valid vulnerabilities array and no scan error. Fixable high or critical findings block the rebuild, and Kind integration tests must pass before promotion.
- **Build provenance** - SBOM generation and artifact attestation tracking in Release workflow
- **GitHub Dependabot** - Automated dependency update suggestions (not automated in CI)

The security rebuild uploads one combined SARIF report after a successful manual rebuild on `develop` or a successful promotion on `main`. Findings shared by both architectures appear once. The original scan reports are available in the workflow artifacts.

## Required Secrets & Configuration

Core CI/CD runs on GitHub's built-in features plus a small set of repository secrets for the hardened-image and quality-scan integrations:

### Repository Secrets

| Secret | Required | Purpose |
|--------|----------|---------|
| `DOCKER_HUB_RO_USER` / `DOCKER_HUB_RO_PAT` | Yes | Read-only Docker Hub credentials for pulling the `dhi.io` Hardened Python base image (CI builds, scheduled rebuilds, release builds) |
| `SONAR_TOKEN` | Recommended | SonarCloud analysis on `main` pushes and PR-decorating scans (steps skip gracefully when unset) |
| `SNYK_TOKEN` | Recommended | Snyk container and dependency scanning |

### GitHub Actions Built-ins

- **GITHUB_TOKEN** - Automatically provided by GitHub Actions
  - Used for container registry push (`ghcr.io/${{ github.repository }}`)
  - Used for CodeQL analysis and SARIF upload
  - Passed to `softprops/action-gh-release` through its `token` input for release creation
  - Permissions are job-specific: review each job's `permissions` block. Release creation uses `contents: write` and `attestations: write`; container publishing uses `packages: write` and `id-token: write`; CodeQL/SARIF uploads use `security-events: write`

### Optional Enhancements

- **Repository branch protection rules** - Require CI workflow success before merging to `main`
- **GitHub Security settings** - Enable "Require status checks to pass before merging"
- **Dependabot alerts** - Enable in repository settings for automated vulnerability notifications

## Local CI Simulation

Test your changes match CI requirements before pushing:

```bash
make all        # Run format, lint, type-check, test, security (full CI pipeline)
make format     # Ruff format code
make lint       # Ruff check + pyright
make type-check # mypy + pyright strict
make test       # pytest
make test-cov   # pytest with coverage report (HTML + terminal)
make security   # Semgrep code scan
```

**Note:** `make all` runs the full CI pipeline including code analysis. Security scanning via GitHub Actions (CodeQL, Snyk) runs separately in automated workflows.

## Contributing to CI/CD

When adding new workflows or modifying existing ones:

1. Commit directly to `develop`
2. Verify all workflow runs complete successfully
3. Document any new secrets or configuration
4. Update this file with workflow changes
5. For versioned changes, open a `develop` → `main` release PR and merge only with approval

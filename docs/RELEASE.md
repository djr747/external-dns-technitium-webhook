# Release Workflow Guide

This document describes the complete release process for the ExternalDNS Technitium Webhook project.

## Overview

Releases are **automated and triggered by version changes** in `pyproject.toml`. The workflow detects when the `version =` line changes and automatically creates a release.

## Release Process

### Step 1: Update Version and CHANGELOG

When ready to release:

```bash
# 1. Update pyproject.toml version
# Current: version = "2.0.5"
# Change to: version = "2.0.6"

# 2. Update CHANGELOG.md with entry for new version
# Add section like:
# ## [v2.0.6] - YYYY-MM-DD
# ### Changed
# - Bump fastapi from 0.168.4 to 0.170.4

# 3. Commit pyproject.toml, pylock.toml, and CHANGELOG.md together
git add pyproject.toml pylock.toml CHANGELOG.md
git commit -m "release: prepare v2.0.6 - dependency updates"
```

### Step 2: Create Pull Request

Commit directly to `develop`, push it, and create a release pull request from
`develop` to `main`:

```bash
git push origin develop
gh pr create --base main --head develop \
  --title "release: v2.0.6" \
  --body "Release version 2.0.6 with dependency updates"
```

### Step 3: Merge and Watch Release Pipeline

When you **merge the `develop` → `main` release PR**, the release workflow automatically:

1. **check-version-changed**: Detects that `version =` line changed ✅
2. **validate-version**: Extracts version from pyproject.toml
3. **create-git-tag**: Creates git tag `v2.0.6` and pushes
4. **create-release**: Creates GitHub Release with auto-generated notes
5. **build-and-publish-container**:
   - Builds multi-arch Docker image (linux/amd64, linux/arm64)
   - Pushes to GitHub Container Registry
   - Generates and uploads SBOM (SPDX format)
   - Runs Snyk security scan
   - Signs image with Cosign

**Monitor the workflow:**

```bash
# Watch release.yml execution
gh run watch -R djr747/external-dns-technitium-webhook

# Or check release job details
gh run list --workflow=release.yml --limit=1
```

## Dependency Updates

### Production Dependencies (fastapi, uvicorn, httpx, pydantic)

Dependabot pip PRs target `develop`, but they only edit `pyproject.toml` and
cannot regenerate `pylock.toml`. Treat them as proposals and consolidate the
intended updates into one commit on `develop` with the regenerated lockfile,
required patch version, and changelog. Then open the `develop` → `main` release
PR.

### Development Dependencies (pytest, ruff, mypy)

`semgrep` is intentionally installed separately from the shared development
environment because its OpenTelemetry constraint conflicts with newer FastAPI
releases. CI runs it in the isolated security workflow, and `make security`
uses the pinned version through `uvx`.

Development-only updates land on `develop`. They do not require a runtime
lockfile change when the exported runtime lock is unchanged, and they do not
create a release until a version change reaches `main` through the release PR.
Include them in the next release's changelog and run the full local gates.

## Troubleshooting

### Release didn't trigger after merge

**Check:**

1. Was `version =` line changed in pyproject.toml?
2. Look at workflow run details in Actions tab
3. Check `check-version-changed` job output

### Container image not built

**Check:**

1. Is `build-and-publish-container` job running?
2. Check Docker registry push logs
3. Verify registry credentials are valid

### SBOM upload failed

**Solution:**

- Release.yml uses `gh release upload` with permissions
- If it fails, check `contents: write` permission is set in workflow

### Forgot to bump version

**Problem:** Merged changes but forgot to update `version =` in pyproject.toml

**Solution:**

1. Commit the version and changelog changes on `develop`
2. Push `develop` and open or update the `develop` → `main` release PR
3. Merge that PR with approval; do not push a version bump directly to `main`

## Important Files

| File | Purpose |
| ------ | --------- |
| `pyproject.toml` | Version source of truth (`version = "X.Y.Z"`) |
| `CHANGELOG.md` | Release notes and history |
| `.github/workflows/release.yml` | Release automation pipeline |
| `.github/dependabot.yml` | Dependency update configuration |

## Version Numbering

Use [Semantic Versioning](https://semver.org/):

- **MAJOR** (e.g., 3.0.0): Breaking changes
- **MINOR** (e.g., 2.1.0): New features, backward compatible
- **PATCH** (e.g., 2.0.6): Bug fixes, dependency updates

**Example progression:**

- 2.0.5 (last release)
- 2.0.6 (dependency and security updates)
- 2.1.0 (new feature added)
- 3.0.0 (breaking changes)

## Release Automation Details

### What Gets Pushed to Registry

When a release is created:

1. **Container Image**
   - Base: Docker Hardened Image `dhi.io/python:3.14-debian13` (Docker-patched, rebuilt on schedule)
   - Architecture: linux/amd64, linux/arm64
   - Tags: `X.Y.Z`, `X.Y`, and `X` (for example, `1.0.10`, `1.0`, and `1`); stable releases also update `latest`
   - Signature: Cosigned with project key

The scheduled security rebuild later refreshes the mutable `latest` and `latest-patched` tags daily with the current Docker Hardened Images base image. It never retags `X.Y.Z`, `X.Y`, or `X`; those tags change only when the release workflow publishes a matching new release. Pin `X.Y.Z` or an image digest when deployment reproducibility is required.

2. **SBOM (Software Bill of Materials)**
   - Format: Anchore/SPDX
   - Includes: All Python dependencies with versions
   - Uploaded to GitHub Release

3. **Security Scan Results**
   - Snyk scan: Known CVE vulnerabilities
   - JSON and SARIF reports: Available in the release workflow artifacts.

4. **GitHub Release**
   - Release notes generated by the release workflow from commit history
   - Includes container image artifact references
   - SBOM attached

### Permissions

The release workflow requires:

- `contents: write` - Create tags, releases, push changes
- `packages: write` - Push Docker images
- `id-token: write` - Cosign image signing

## Troubleshooting

### Release didn't trigger after merge

**Check:**

1. Was `version =` line changed in pyproject.toml?
2. Look at workflow run details in Actions tab
3. Check `check-version-changed` job output

### Container image not built

**Check:**

1. Is `build-and-publish-container` job running?
2. Check Docker registry push logs
3. Verify registry credentials are valid

### SBOM upload failed

**Solution:**

- Release.yml uses `gh release upload` with permissions
- If it fails, check `contents: write` permission is set in workflow

## FAQs

**Q: How do I trigger a release?**
A: Prepare the version and changelog on `develop`, open a `develop` → `main`
release PR, and merge it after approval. The push to `main` triggers the workflow.

**Q: What if a dev dependency has a critical security fix?**
A: Dev dependency updates don't trigger releases (version detection skips them). The fix will be included in your next production release.

**Q: How do I rollback a release?**
A: Releases are immutable in this setup. Create a new patch release fixing the issue instead.

**Q: Can multiple people work on releases simultaneously?**
A: All release preparation lands on `develop`. Coordinate version numbers and
changelog edits there, then use one reviewed `develop` → `main` release PR.

**Q: What's in the SBOM?**
A: All Python dependencies (from pyproject.toml requirements). Useful for compliance, license tracking, and security audits.

**Q: How long does the full release take?**
A: Typically 5-10 minutes:

- 1 min: Version validation
- 3-5 min: Container build + scan
- 1 min: SBOM generation + upload
- 1 min: GitHub release creation

## See Also

- [CHANGELOG.md](../CHANGELOG.md) - Release history
- [.github/workflows/release.yml](../.github/workflows/release.yml) - Automation source
- [.github/dependabot.yml](../.github/dependabot.yml) - Dependency update config

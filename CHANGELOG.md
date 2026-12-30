# Changelog

All notable changes to this project will be documented in this file.

## [v2.0.6] - 2026-12-30

### Fixed

- Bumped `httpx2` from 2.18.1 to 2.18.4 (and `httpcore2` from 2.18.1 to
  2.18.4) with a regenerated `pylock.toml`, resolving the two HIGH Snyk
  findings that failed the nightly dependency gate:
  SNYK-PYTHON-HTTPX2-24783607 (CVE-2026-147464, fixed in 2.18.2) and
  SNYK-PYTHON-HTTPX2-24783671 (CVE-2026-157059, fixed in 2.18.2). The
  2.18.4 release also includes the fix for CVE-2026-161138
  (GHSA-7px4-cqxm-cg2p), so the upgrade goes beyond Snyk's minimum fix.

### Changed

- Bumped `fastapi` from 0.168.4 to 0.170.4 and refreshed the runtime lock's
  transitive pins: `annotated-types` 0.9.0, `anyio` 4.17.0, and
  `python-dotenv` 1.2.5.
- Development tooling: `coverage` from 7.18.0 to 7.18.1 and `multidict` from
  7.2.1 to 7.3.0.
- Security tooling: `bandit[toml]` from 1.8.6 to 1.9.4 and `semgrep` from
  1.180.0 to 1.190.0 in both CI and `make security`. Pinned `pip-audit` to
  2.10.1 in the security workflow; its report-only behavior is unchanged.
- CI/release action pins: CodeQL from 4.39.5 to 4.39.7, SonarQube Scan from
  8.5.1 to 9.0.0, Codecov from 7.1.1 to 7.2.0, and
  `softprops/action-gh-release` from 3.0.5 to 3.1.1. The release action now
  receives the existing GitHub token through its `token` input for v3.1.1
  compatibility.

## [v2.0.5] - 2026-12-22

### Changed

- Bumped `starlette` from 1.10.0 to 1.11.2 with a regenerated `pylock.toml`,
  resolving the two HIGH Snyk findings failing the nightly dependency gate:
  SNYK-PYTHON-STARLETTE-24583851 (CVE-2026-155725, HIGH, allocation of resources
  without limits or throttling via the multipart form `charset` codec, fixed in
  1.11.0) and SNYK-PYTHON-STARLETTE-24633707 (CVE-2026-156195, HIGH, allocation
  of resources without limits or throttling via route matching, fixed in 1.11.2).
  Neither behaviour change affects this webhook: it defines no path-parameter
  routes and parses no multipart forms.
- Bumped `fastapi` from 0.165.2 to 0.168.4, `uvicorn[standard]` from 0.56.0 to
  0.58.0, and `prometheus-client` from 0.26.0 to 0.27.0 (runtime and dev group),
  with a regenerated `pylock.toml`. The fastapi 0.166-0.168 releases add
  lifespan/`Annotated`/context-manager dependency support (additive only);
  uvicorn 0.57 adds an off-by-default `--timeout-lame-duck` flag and 0.58
  auto-selects `zttp`/`zuvloop` only when installed (neither is present);
  prometheus-client 0.27 tightens label/histogram validation, which the
  webhook's metrics already satisfy. `httpx2`, `pydantic`, and `pydantic-settings`
  were already at their latest releases.
- Transitive lock refresh: `idna` 3.22, `opentelemetry-api` 1.46.2, `pyyaml`
  6.0.5.
- Development tooling: `ruff` from 0.17.6 to 0.17.8, `mypy` from 2.4.1 to
  2.5.0, and `tox` from 4.67.21 to 4.71.1. These are dev-only pins, not part
  of the runtime `pylock.toml` export or the shipped image, so the lock and
  the built artifact are unchanged. The full gate suite (ruff format/check,
  mypy, pyright, and `tox -e py` with 496 tests at 100% coverage) passes on
  the new versions.
- Integration test harness: ExternalDNS controller bumped from v0.23.0 to
  v0.24.0 via the image-tag override in
  `tests/integration/helm/external-dns-values.yaml` (chart pin remains 1.22.0),
  so the webhook integration suite exercises the current controller. The
  webhook provider contract edtw implements is unchanged between v0.23.0 and
  v0.24.0.

## [v2.0.4] - 2026-12-09

### Added

- `release-readiness` job in the CI workflow: on pull requests targeting
  `main` that change the version, validates the release inputs (SemVer
  version in `pyproject.toml`, unique non-empty `CHANGELOG.md` section for
  the version, no pre-existing tag) with `::error::` annotations, so a
  broken release is caught before it lands on main. Pull requests that do
  not change the version are not releases and pass through without
  validation. Mirrors the kube-oidc-issuer-reflector release-readiness gate.

### Changed

- Snyk scans pinned to the `djr747` organisation (`--org=djr747` on the
  container, dependency, monitor, and release-time scans) and the dependency
  test/monitor scans associated with the public repo (`--remote-repo-url`),
  so scans attribute to the Open Source plan instead of consuming
  Private-manifest quota.

## [v2.0.3] - 2026-12-08

### Changed

- Bumped `httpx2` from 2.16.2 to 2.18.1 with a regenerated `pylock.toml`,
  resolving three Snyk findings: SNYK-PYTHON-HTTPX2-23745904 (CVE-2026-142020,
  HIGH, improper handling of highly compressed data / data amplification),
  SNYK-PYTHON-HTTPX2-23745906 (MEDIUM, insufficiently protected credentials),
  and SNYK-PYTHON-HTTPX2-23745948 (MEDIUM, inefficient algorithmic complexity).
  SNYK-PYTHON-HTTPX2-23745956 (HIGH, allocation of resources without limits)
  has no fixed release upstream and remains open.
- Bumped `fastapi` from 0.165.0 to 0.165.2 (OpenTelemetry 1.46 logging
  compatibility), `uvicorn[standard]` from 0.55.0 to 0.56.0 (HTTP/2
  truncation and shutdown fixes; the new `--limit-connection-max-age`
  option is off by default), and `pydantic-settings` from 2.16.3 to
  2.16.4, with a regenerated `pylock.toml`.
- Development tooling: `coverage` from 7.17.5 to 7.18.0 and `tox` from
  4.67.17 to 4.67.21.
- CI/release action pins: `astral-sh/setup-uv` from v10.4.0 to v10.4.2 and
  `softprops/action-gh-release` from v3.0.4 to v3.0.5.
- Security gate: raised the Snyk dependency gate `--severity-threshold` from
  medium to high (authorized 2026-12-08, review 2026-03-08) because
  SNYK-PYTHON-PYYAML-23352466 (MEDIUM) has no fixed upstream release and the
  production package parses no YAML (tests only, `safe_load` on repository
  files). HIGH and above findings still fail the gate; the container scan
  stays at threshold low and CodeQL/dependency scans are unchanged.

## [v2.0.2] - 2026-11-29

### Changed

- Consolidated runtime and development dependency bumps with a regenerated
  `pylock.toml`: fastapi 0.165.0, uvicorn 0.55.0, httpx2 2.16.2,
  pydantic 2.14.4, pydantic-settings 2.16.3, kubernetes 37.0.3,
  pytest-asyncio 1.5.0, coverage 7.17.5, tox 4.67.17, ruff 0.17.6.
- Dependabot now routes GitHub Actions updates to `develop` (previously
  `main` only) and groups `httpx2` into the app-dependencies updates.
- Workflow action pins synced to latest tags: codeql-action 4.39.5
  (unified across workflows), sonarqube-scan-action 8.5.1,
  login-action 4.8.0, kind-action 1.15.2, action-gh-release 3.0.4,
  setup-uv 10.4.0, sbom-action 0.24.4.

## [v2.0.1] - 2026-11-16

### Changed

- Scheduled security rebuilds now patch eligible Debian OS packages from Snyk
  findings with Copa, scan both architectures, and run the Kubernetes
  integration suite before promoting mutable image tags. Automatic runs are
  limited to `main`; manual runs may also use `develop`, where tags are not
  promoted.
- Refresh runtime and development dependency pins, lock data, and GitHub
  Actions used by CI and security workflows.

### Fixed

- Use Copa's supported `--version` flag so remediation can proceed.
- Fail the security rebuild when either final Snyk report is missing, invalid,
  or contains a scan error instead of counting it as zero vulnerabilities.

## [v2.0.0] - 2026-10-14

### Added

- SonarCloud analysis now runs on same-repo pull requests with PR
  decoration, in addition to the existing `main`-branch scan.

### Changed

- **Breaking (source builds):** the container base image migrated from
  Chainguard Python to Docker Hardened Images `dhi.io/python:3.14-debian13`.
  Building from source (or running the CI/rebuild workflows) now requires
  read-only DHI registry credentials (`DOCKER_HUB_RO_USER` /
  `DOCKER_HUB_RO_PAT`). Published GHCR images are unaffected.
- Dependency management now uses a committed PEP 751 lock (`pylock.toml`)
  generated with `uv export` from `pyproject.toml` as the single source of
  truth; CI fails on a stale lock. `uv.lock` remains a local intermediate
  and stays gitignored.
- CI runners pinned to `ubuntu-26.04`; GitHub Actions, CodeQL, semgrep and
  SBOM tooling updated to current pins; dev dependencies pinned exactly.
- Runtime and development dependencies refreshed to current pins:
  `uvicorn[standard]` 0.54.0, `httpx2` 2.13.1, `ruff` 0.17.0 (transitive
  `starlette` 1.8.0 via the lock).
- Snyk gate policy aligned with the sibling project: only **fixable**
  critical/high findings block the pipeline; unfixable findings are
  listed in the job summary for triage.

### Fixed

- Kind integration tests now pull the node image on the Kind side
  (`ctr -n k8s.io pull`), removing the fragile daemon-side retag.

### Removed

- Nightly Chainguard Python version-check workflow (obsolete with the
  floating DHI base tag).

## [v1.1.1] - 2026-09-19

### Fixed

- Refactor record target rendering and test fixtures/assertions to clear all ten open
  SonarCloud maintainability findings identified after the v1.1.0 release.

## [v1.1.0] - 2026-09-19

### Added

- ExternalDNS v0.23.0 compatibility, including the GA `external-dns.kubernetes.io/`
  annotation prefix, explicit Helm chart policy configuration, and the upstream 32 MiB
  webhook request/response limit.
- Explicit `managedRecordTypes` examples for all 17 DNS record types supported by the
  webhook: A, AAAA, NS, CNAME, PTR, MX, TXT, SRV, NAPTR, DNAME, TLSA, ANAME, CAA, URI,
  SSHFP, SVCB, and HTTPS, including TLSA source support added by ExternalDNS v0.23.0.
- Live Kubernetes integration coverage that creates, reads, and deletes every supported
  record type through the webhook and verifies persistence in Technitium.

### Changed

- Update the integration test to ExternalDNS v0.23.0 on Helm chart 1.22.0.
- Update Uvicorn to 0.53.0, HTTPX2 to 2.13.0, Ruff to 0.16.8, and Pyright to 1.1.414;
  all other Python requirements already resolve to their latest compatible releases.
- Update pinned Codecov, CodeQL, Docker Buildx/Build Push/QEMU, Helm Kind, Anchore SBOM,
  and Anchore Scan actions to their latest immutable revisions.
- Update integration infrastructure to Kind v0.33.0 and cert-manager v1.21.2; Technitium
  DNS Server 15.4.0 remains the current release.

### Fixed

- Use Technitium's documented SSHFP enum fields and pipe-delimited SVCB/HTTPS parameters,
  and translate their API response forms back to ExternalDNS presentation format.
- Return an actual HTTP 429 response when the webhook rate limit is exceeded instead of
  allowing middleware exception wrapping to turn the response into HTTP 500.
- Validate every supported record type with a live create/read/delete round trip, including
  RFC-shaped SRV ownership and correctly sized SHA-256 TLSA association data.
- Normalize Snyk's null SARIF security severities before upload while retaining explicit
  high/critical vulnerability gates for security, scheduled rebuild, and release workflows.
- Remove the obsolete release-only zlib waiver now that the Wolfi base image contains the
  patched package; all release vulnerability gates remain strict.
## [v1.0.16] - 2026-08-09

### Fixed

- Preserve the token issued to a temporary primary-health probe before its authenticated zone query, preventing false `invalid-token` failures during failback detection.
- Prevent a token renewal completing after failover or failback from installing a token issued by the previous endpoint on the newly active client.

### Changed

- Update FastAPI to 0.141.1, HTTPX2 to 2.10.0, Pydantic Settings to 2.15.0, Uvicorn to 0.52.1, Ruff to 0.16.2, and all CodeQL actions to 4.37.3.

## [v1.0.15] - 2026-07-28

### Changed

- Update FastAPI to 0.140.13, httpx2 to 2.9.1, prometheus-client to 0.26.0, and Ruff to 0.16.0.

## [v1.0.14] - 2026-07-25

### Fixed

- Update 204 response to external DNS logs.

## [v1.0.13] - 2026-07-25

### Fixed

- Remove redundant `exc_info=True` from `logger.error()` calls inside exception handlers; use `logger.exception()` which always includes the traceback (SonarCloud code-smell remediation).

## [v1.0.12] - 2026-07-25

### Security

- TLS certificate and hostname verification are now mandatory for Technitium connections. The unsupported `TECHNITIUM_VERIFY_SSL` setting is rejected; private CAs remain supported through `TECHNITIUM_CA_BUNDLE_FILE`.

### Fixed

- Register catalog membership through Technitium's documented zone-options API and read the documented `catalog` response field.
- Refuse to move a managed zone that already belongs to a different catalog, and fail initialization when the requested membership cannot be applied or verified.
- Verify catalog membership explicitly in the Kubernetes integration test after the Helm deployment starts.
- Refactor exception and integration-cleanup tests to satisfy SonarCloud rules without weakening their assertions or swallowing assertion failures.

### Changed

- Correct and consolidate deployment, TLS, API, workflow, image-tag, and monitoring documentation to match the implementation.

## [v1.0.11] - 2026-07-24

### Changed

- Update Kubernetes integration test components: Kind v0.32.0, cert-manager v1.21.0, Technitium DNS 15.4.0, and external-dns Helm chart 1.21.1.

### Fixed

- Preserve exception tracebacks in application logging.
- Isolate exception assertions and test global state for Sonar code-smell remediation.

## [v1.0.10] - 2026-07-21

### Security

- Require HTTPS for all webhook-to-Technitium primary and failover endpoints, preserve certificate-chain and hostname validation, and require TLS 1.2 or newer.
- Reject attempts to disable TLS verification at configuration and client initialization; private and self-signed CAs are supported through `TECHNITIUM_CA_BUNDLE_FILE`.

### Improved

- Document the HTTPS-only Technitium connection requirement and private-CA deployment path.

## [v1.0.9] - 2026-07-20

### Improved

- Updated pinned Dependabot action revisions for Snyk Python (`v0.5.0` → `v1.0.0`), CodeQL upload-sarif (`v4`), CodeQL analyze (`v4`), and Codecov upload (`v7.0.0`) to current verified immutable SHAs.

## [v1.0.8] - 2026-07-20

### Fixed

- Skip token-dependent Snyk jobs on Dependabot pull requests, where GitHub does not provide repository secrets.

### Improved

- Keep CodeQL, Semgrep, Grype, and SBOM checks enabled for Dependabot pull requests.

## [v1.0.7] - 2026-07-19

### Fixed & Improved

- **pydantic-settings 2.14.2 security update**: Bumped pydantic-settings to 2.14.2 addressing upstream CVE-related fixes for secure deserialization and env-var handling.
- **Immutable latest stable GitHub Action pins**: Pinned all GitHub Actions to their latest immutable versions (e.g. `@v5` → `@<commit-sha>`) to prevent supply-chain drift on tag reuse.
- **Docker-tag ref-name shell hardening**: Replaced unquoted `${REF_NAME}` expansions in Docker tag logic with `set -euo pipefail` guards and explicit quoting to prevent word-splitting on hyphenated refs.
- Correct Docker image tag sanitization in CI for branch names containing slashes.
- **Kubernetes integration test dependency pinning**: CI integration job now installs pinned project dev dependencies via `pip install -e ".[dev]"` (including httpx2) instead of drifting unpinned `pytest pytest-asyncio httpx kubernetes` declarations, resolving collection failures caused by the integration test importing `httpx2==2.7.0`.
- Update FastAPI, Uvicorn, Kubernetes client, Ruff, and Mypy to current Dependabot versions.

### Added

- **Dependabot cooldowns**: Configured `schedule.cooldown_hours` in `.github/dependabot.yml` to batch dependency updates and reduce noisy PR churn.

## [v1.0.6] - 2026-03-06

**Fixed & Improved:**

- **Startup readiness and deploy stability**:
  - Refactored FastAPI lifespan startup in `main.py` to run `setup_technitium_connection()` as a background task instead of blocking server startup.
  - Webhook now accepts connections on port `8888` immediately at process start; requests return `503` until initialization completes.
  - Added graceful shutdown handling that waits for the setup task when still in progress.
- **Health check startup delay**:
  - Added `STARTUP_DELAY_SECONDS` configuration (default `10.0`) in `config.py`.
  - Added startup delay tracking in `health.py` via `set_health_server_start_time()` and `is_startup_delay_complete()`.
  - Updated `/health` and `/healthz` to return `503` during startup grace period before reporting ready.
  - Updated `server.py` to record health server start time when the health thread starts.
- **Version management cleanup**:
  - Updated package version source in `__init__.py` to read from installed package metadata (`importlib.metadata.version`) with a development fallback (`0.0.0+dev`) when metadata is unavailable.
- **Sonar and maintainability cleanups**:
  - `technitium_client.py`: replaced `_post()` `TypeVar` pattern with generic type parameter syntax (`_post[T: BaseModel]`).
  - `logging_utils.py`: simplified control-character regex by removing duplicate newline/carriage-return entries from the character class.
  - `tests/integration/fixtures/init-technitium.sh`: redirected error output messages to `stderr` (`>&2`) for script consistency.

**Added:**

- **New unit test coverage**:
  - Added `tests/unit/test___init__.py` to validate both `__version__` paths (metadata-present and metadata-missing fallback).
  - Added lifespan shutdown branch tests in `tests/unit/test_main.py` for:
    - waiting for setup task completion on shutdown
    - no extra wait when setup task is already complete
  - Added comprehensive startup delay tests in `tests/unit/test_health.py` for delay enabled/disabled/not-set and `/health` + `/healthz` behavior during delay windows.

**Documentation:**

- Updated `README.md` with:
  - `STARTUP_DELAY_SECONDS` environment variable documentation
  - explicit non-blocking startup behavior notes
  - guidance for tuning startup delay on slow Technitium environments
- Updated `docs/MONITORING.md` with:
  - startup sequence details (immediate bind + background initialization)
  - startup delay behavior and tuning examples
  - Kubernetes probe timing guidance relative to `STARTUP_DELAY_SECONDS`
- Updated `helm/values-webhook-example.yaml` comments to clarify probe inheritance and startup-delay tuning recommendations.

## [v1.0.5] - 2026-03-06

**Changed:**

- **Separated Failback from Token Renewal**: Refactored health check and failback logic into independent background task
  - Created new `auto_attempt_failback()` function that runs continuously at configurable polling interval
  - Added `HEALTH_POLLING_INTERVAL_SECONDS` environment variable (default: 15 seconds) for failback polling frequency
  - Removed failback logic from `auto_renew_technitium_token()` to keep it focused solely on token renewal (20 min success / 1 min failure intervals)
  - Added `_run_failback_health_check_cycle()`, `_validate_primary_endpoint_health()`, `_attempt_failback_to_primary()`, and `_probe_primary_endpoint()` functions
  - Added `PrimaryProbeResult` dataclass to encapsulate primary endpoint probe results
  - This separation enables much faster failback detection (15s default vs previous 5-minute minimum) while maintaining stable token renewal timing
- **Enhanced AppState Management**:
  - Added `_failback_task` field to track the failback background task
  - Added `start_failback_attempts()` method to launch failback polling loop
  - Updated `close()` method to cancel both token renewal and failback tasks gracefully
  - Failback task starts automatically during `setup_technitium_connection()`
- **Improved Error Sanitization** in handlers.py:
  - Enhanced parameter redaction logic with explicit `redaction_string` variable and clearer regex replacement implementation
  - Improved maintainability and readability of sensitive data filtering
- **Configuration Enhancement**:
  - Added `health_polling_interval_seconds: float = 15.0` to `Config` class for configurable health check polling

**Added:**

- **Comprehensive Test Coverage for Failback Polling**:
  - Added 491+ lines of new tests in `test_main.py` covering:
    - `test_auto_attempt_failback_continuous_polling()` - validates continuous polling loop
    - `test_auto_attempt_failback_cancellation()` - ensures clean task cancellation
    - `test_run_failback_cycle_validates_current_and_attempts_primary()` - validates health check cycle
    - `test_validate_primary_endpoint_health_success()` / `_failure()` - endpoint validation tests
    - `test_attempt_failback_success()` / `_skips_when_already_on_primary()` - failback execution tests
    - `test_probe_primary_endpoint_*()` - comprehensive probing tests for various scenarios (success, auth failure, connection error, zone errors, etc.)
    - `test_normalize_catalog_membership()` - catalog zone normalization tests
  - Added 179+ lines of new tests in `test_app_state.py` covering:
    - `test_start_failback_attempts()` - validates failback task startup
    - `test_start_failback_attempts_does_not_restart_running_task()` - prevents duplicate tasks
    - `test_close_cancels_both_token_and_failback_tasks()` - validates cleanup of both background tasks
  - Added 9 lines of resilience tests, 13 lines of client tests
  - **Removed** `test_python_version.py` (13 lines) - no longer needed

**CI Dependencies:**

- Bumped `codecov/codecov-action` from v4 to v5
- Bumped `sonarsource/sonarcloud-github-action` from v2 to v5
- Bumped `docker/login-action` from v3 to v4
- Bumped `docker/setup-qemu-action` from v3 to v4

**Documentation:**

- **Failover/Failback Documentation Improvements**: Updated all documentation to reflect independent polling-based health check implementation
  - Documented `HEALTH_POLLING_INTERVAL_SECONDS` environment variable (default: 15 seconds) in README, MONITORING, CREDENTIALS_SETUP, and ARCHITECTURE docs
  - Clarified that failover is event-driven (on connection errors) while failback uses independent polling loop
  - Updated architecture diagrams and timing tables to show separated `auto_attempt_failback()` and `auto_renew_technitium_token()` functions
  - Corrected environment variable examples in architecture doc (replaced obsolete `TECHNITIUM_API_URL`/`TECHNITIUM_API_TOKEN`)
- **Technitium Cluster References**: Added external documentation links (technitium.com/dns, GitHub APIDOCS, RFC 9432) across README, MONITORING, CREDENTIALS_SETUP, ARCHITECTURE docs
- **README Enhancements**: Added "Cluster Failover Behavior" section explaining polling model with primary/secondary role detection

## [v1.0.4] - 2026-03-03

**Fixed & Improved:**

- **Runtime Failover Support**: Implemented automatic failover mechanism for connection failures
  - Added `try_failover_endpoints()` method to rotate through `TECHNITIUM_FAILOVER_URLS` on connection errors
  - Added `try_failback_to_primary()` method with periodic (5-min) health checks to detect primary recovery
  - Connection errors in `get_records` and `apply_record` handlers now trigger failover with automatic retry
  - Non-connection API errors return 400 Bad Request without failover attempt
  - Detects primary (writable) vs secondary (read-only) nodes via `_check_zone_status()`
  - Returns 503 "No writable endpoint available" when all failover options are read-only
  - Circuit breaker properly reset when switching endpoints to clear inherited failure state
  - Automatic failback to primary endpoint when it recovers and is writable (separate 5-min timing)
- **Enhanced Error Detection**: Implemented `_is_connection_error()` pattern matching to distinguish network errors from API errors
- **Improved Test Coverage**: Expanded test suite from 352 to 367 tests
  - Added 8 new failover scenario tests covering:
    - `test_get_records_failover_retry_fails` - get_records retry after failover fails (handlers)
    - `test_apply_record_failover_success_on_retry` - successful retry after failover (handlers)
    - `test_apply_record_failover_all_endpoints_fail` - all failover endpoints exhausted (handlers)
    - `test_apply_record_failover_retry_fails` - apply_record retry after failover fails (handlers)
    - `test_apply_record_failover_all_read_only` - all failover endpoints are read-only (handlers)
    - Plus 3 additional branch coverage tests for edge cases
  - Achieved 99% overall coverage:
    - `handlers.py` at 100% (302 lines fully covered)
    - `technitium_client.py` at 100% (244 lines fully covered)
    - `models.py`, `config.py`, `resilience.py` at 100%
    - Only 8 defensive edge cases remaining in `app_state.py` (nested exception handlers in failback logic)
- **Type Safety Improvements**: Replaced all `type: ignore` comments with proper `cast()` usage
  - Updated test code to use explicit type casting via `typing.cast()`
  - Fixed all type checker warnings (ruff, mypy, pyright)
  - Maintained zero type errors and zero warnings across linting
- **Code Quality**: All quality checks passing
  - Ruff format/lint: 0 errors, 0 warnings
  - mypy strict: Success
  - pyright: 0 errors, 0 warnings
  - 357 tests passing

## [v1.0.3] - 2026-03-01

**Changed:**

- Removed unnecessary `async` keywords from functions that don't perform I/O (SonarCloud findings):
  - `app_state.py`: Converted `ensure_ready()` and `ensure_writable()` to sync methods (only boolean checks)
  - `handlers.py`: Converted `health_check()`, `negotiate_domain_filter()`, and `adjust_endpoints()` to sync (pure data manipulation, response construction)
  - `main.py`: Converted route wrappers `domain_filter` and `adjust` to sync (only call sync handlers)
- Updated all test calls and mocks to reflect the async-to-sync changes:
  - Removed `await` keywords from test calls to now-sync functions
  - Converted test mocks from `AsyncMock()` to `Mock()` for now-sync methods
  - Updated assertion methods from `assert_awaited_once_with()` to `assert_called_once_with()`
- Maintained all I/O-bound operations as genuinely async:
  - `get_records()` and `apply_record()` handlers remain async (call Technitium API)
  - Route wrappers `records` and `apply` remain async (await real I/O)
- Verified no blocking behavior: all sync conversions were for guard functions or pure data manipulation with microsecond execution time
- Test coverage maintained at 100% with 335 tests passing, 0 warnings
- Ruff/pyright: all checks passing with zero errors and warnings

## [v1.0.2] - 2026-03-01

**Fixed & Improved:**

- Addressed the remaining SonarCloud high issues including
  complexity warnings, redundant exception classes and regex cleanup.
- Refactored `technitium_client._post_raw` and `handlers.get_records`
  by extracting helpers (`_parse_response`, `_record_stream`,
  `_extract_targets`) which reduced cognitive complexity.
- Hardened TLS configuration: simplified `TECHNITIUM_VERIFY_SSL`
  override logic and added comprehensive tests; removed nosonar
  comment from SSL check.
- Added `tox.ini` and updated `Makefile` to run tests via `tox` so that
  coverage.xml is generated for SonarCloud.  Ensured coverage remains
  ≥95% and removed remaining `# pragma: no cover` directives.
- Enhanced `run_health_server` to explicitly catch and re‑raise
  `SystemExit`/`KeyboardInterrupt` with proper logging and added tests
  for these conditions.
- Fixed multiple shell scripts (`local-ci-setup/*.sh`,
  `tests/integration/fixtures/init-technitium.sh`) by using `[[`
  conditionals and redirecting error messages to stderr; added missing
  return statements and constants where appropriate.
- Added new unit tests covering parser errors, SSL override, stream
  logic, and health/server behaviors; removed unused test module and
  consolidated coverage.
- Updated documentation and README with warnings regarding insecure
  configuration (`TECHNITIUM_VERIFY_SSL`) and clarified build/test
  workflow.
- Minor lint/type updates across repository; no new ruff/pyright
  warnings remain.

## [v1.0.1] - 2026-03-01

**Changed:**

- Refactored API handlers to reduce cognitive complexity and duplicate logic.
  - Introduced generic `_process_changes` with dedicated `_execute_change` helper.
  - Added constant `API_UNAVAILABLE` and helper functions `_handle_circuit_error` and `_log_fetch_metrics`.
  - Extracted error handling for downstream operations and cleaned up asynchronous logic.
  - Converted several async helpers to synchronous when no await was required.
- Improved `main.py` exception handlers with consistent readiness checks and simplified control flow.
- Hardened TLS handling in `technitium_client.py` and added test for minimum_version fallback.
- Removed stray `tests/test_handlers.py`, consolidated unique test,
  and added new unit tests covering `execute_change` helper and keyboard-interrupt path in `domain_filter`.
- Achieved **100% test coverage** by adding missing test paths and reworking existing suites.
- Addressed SonarCloud findings: complexity reductions, constants for literals, comments, `# pragma: no sonar` where appropriate.
- Updated imports, linting, and formatting across codebase; fixed all ruff/pyright warnings.
- Cleaned up test warnings and pyright issues with `type: ignore` annotations as needed.
- Removed outdated sonar analysis toggles and ensured automatic analysis remains enabled.

## [v1.0.0] - 2026-02-28

**Added:**

- **Circuit Breaker** (`resilience.py`): three-state (CLOSED → OPEN → HALF_OPEN) circuit breaker
  protects all Technitium API calls from cascading failures.
  - `CIRCUIT_BREAKER_FAILURE_THRESHOLD` (default `5`) — consecutive failures before the circuit opens.
  - `CIRCUIT_BREAKER_TIMEOUT` (default `60` s) — seconds the circuit stays open before allowing a
    single probe request.
  - Fast rejection (microseconds instead of the full HTTP timeout) when Technitium is unreachable.
  - `circuit_open` Prometheus error counter incremented on each fast rejection.
  - Health check (`GET /`) returns `503` with `{"circuit_breaker": "open"}` while the circuit is open,
    so Kubernetes probes immediately reflect connectivity failures.

- **DNS record cache**: 30-second in-memory cache for `GET /records` to reduce Technitium API load
  with invalidation on write/delete operations and accompanying unit tests.

- **Metrics endpoint**: Prometheus metrics endpoint added at `/metrics` (served on port 8080).

**Fixed:**

- `handlers.py`: corrected Python-2-style `except AddressValueError, ValueError:` to
  `except ValueError:` (`AddressValueError` is a `ValueError` subclass).
- `main.py`: removed a redundant `except KeyboardInterrupt, SystemExit: raise` clause
  (`KeyboardInterrupt` and `SystemExit` are `BaseException` subclasses that `except Exception` never
  catches anyway).
- `technitium_client.py`: eliminated a redundant double-encode of the request body when gzip
  compression is enabled.

- `handlers.py`: invalidate `get_records` cache when a delete is attempted to ensure cache
  consistency after mutations.

**Changed:**

- Cache TTL and invalidation behavior: expose configurable TTL and document cache invalidation
  options (`CACHE_TTL_SECONDS`, notes in docs and help text).
- CI: bumped several GitHub Action versions (`actions/checkout`, `actions/upload-artifact`,
  `actions/download-artifact`) and other workflow maintenance updates.

**Chore / Tests:**

- Formatting and lint fixes (ruff/black) applied to handlers and tests; syntax fixes and test
  hygiene improvements to address warnings and SonarQube findings.

## [v0.4.3] - 2026-02-28

**Changed:**

- Updated documentation across the repository for clarity and accuracy.
- Adjusted CI/CD workflows (`ci.yml`, `release.yml`, `security.yml`) with recent improvements.
- Hardened Helm example values with security defaults (`automountServiceAccountToken=false`, ephemeral-storage limit) and aligned integration test values; clarified catalog env var name.
- Minor code updates in `main.py`, `health.py`, and `technitium_client.py`.
- Bumped package version and `__version__` constants.

**Removed:**

- Deleted outdated issue templates under `issues/` directory.

## [v0.4.2] - 2026-02-27

**Dependencies:**

- **Updated Production Dependencies:**
  - FastAPI: 0.128.0 → 0.131.0 (performance improvements with Pydantic JSON serialization in Rust, deprecated ORJSONResponse and UJSONResponse)
  - Uvicorn[standard]: 0.40.0 → 0.41.0 (improved lifespan shutdown handling, reduced log level for request limit exceeded messages)
  - Pydantic-settings: 2.12.0 → 2.13.1 (bug fixes for bool field regressions, CLI parsing, nested env vars, self-referential models)

- **Updated Development Dependencies:**
  - Kubernetes: 34.1.0 → 35.0.0 (Kubernetes API v1.35.0 support)
  - Ruff: 0.14.14 → 0.15.2 (expanded default rule set, improved linting capabilities)
  - Pyright: 1.1.407 → 1.1.408 (latest version)

## [v0.4.1] - 2025-12-23

**Fixed:**

- **CodeQL Alert Fix:** Refactored token task cleanup to use `asyncio.gather(return_exceptions=True)` instead of `contextlib.suppress()` for better async pattern compliance and clearer static analysis
- Removed unused `contextlib.suppress` import from app_state.py
- **GitHub Advanced Security Warning:** Added explicit `category` to scheduled rebuild Trivy SARIF upload to prevent stale configuration warnings in code scanning

## [v0.4.0] - 2025-12-23

See [release notes](https://github.com/djr747/external-dns-technitium-webhook/releases/tag/v0.4.0) for details.

## [v0.3.1] - 2025-11-17

**Security:**

- **CodeQL Fixes:** Resolved all GitHub CodeQL security advisories for improved code quality
  - Fixed empty except blocks by using `contextlib.suppress()` instead of bare `pass` (py/empty-except)
  - Restructured exception handling to avoid catching `BaseException` unnecessarily
  - Separated system signal handling (KeyboardInterrupt, SystemExit) with immediate re-raise
  - Consolidated duplicate import styles to use single import pattern (py/import-and-import-from)
  
**Code Quality:**

- Improved code clarity in exception handling paths
- Better adherence
- to Python best practices for exception handling
- Reduced CodeQL security findings from 11 open to 1 (container-level CVE only)

**Dependencies:**

- All production dependencies remain unchanged
- Container base image: Chainguard Python latest (patched daily, zero CVEs)

## [0.3.0] - 2025-11-09

**Changed:**

- **CI/CD Pipeline:** Major overhaul of GitHub Actions workflow for improved reliability and efficiency
  - Streamlined multi-architecture Docker builds with artifact-based job separation
  - Added Chainguard Python version guard to prevent drift between test matrix and base image
  - Implemented atomic manifest push after successful testing
  - Enhanced branch tagging and artifact handling for better CI performance
  - Fixed local tag lookup and verification steps
  - Added comprehensive error handling and cleanup in CI jobs

**Added:**

- **Type Safety:** Improved type annotations with proper `Callable` import from `collections.abc` for URL sanitization helpers
- **Test Coverage:** Added comprehensive unit tests for `run_servers()` function covering:
  - Successful server startup paths
  - Health server timeout scenarios
  - Main server exception handling
  - Signal handler registration
  - Timeout and error logging
- **Test Coverage:** Added test for `ensure_ready()` RuntimeError case in app state tests
- **Coverage Enforcement:** Added `fail_under = 95` to coverage configuration to prevent regression below 95% threshold

**Fixed:**

- **Tests:** Fixed test warnings from unhandled thread exceptions by properly mocking server startup in main function tests
- **Code Quality:** Removed pragma-no-cover shortcuts in favor of proper test coverage for all code paths

## [0.2.9] - 2025-11-03

**Dependencies:**

- Bump fastapi from 0.120.4 to 0.121.0 - adds support for dependencies with scopes and scope="request" for early-exit dependencies

**Documentation:**

- Add comprehensive release workflow documentation in `docs/RELEASE.md`
- Update `copilot-instructions.md` with detailed release workflow section
- Document production vs development dependency separation and automated release triggering

## [0.2.8] - 2025-11-03

**Fixed:**

- **Release Notes:** Corrected base image references in release notes and OCI labels from incorrect "Red Hat UBI10" to actual "Chainguard Python"

## [0.2.7] - 2025-11-03

**Fixed:**

- **Release Automation:** Fixed SBOM and security scan upload in release workflow - added `contents:write` permission to container build job and switched from `softprops/action-gh-release` to `gh release upload` CLI for more reliable asset uploads

## [0.2.6] - 2025-11-02

**Changed:**

- **Release Automation:** Consolidated all release logic into single `release.yml` workflow - removed `auto-tag-on-main.yml`. Workflow now triggers on `pyproject.toml` changes to main, creates git tag, creates GitHub release, then builds/publishes container.

## [0.2.5] - 2025-11-02

**Fixed:**

- **Release Automation:** Simplified release workflow to use GitHub's standard tagging pattern - auto-tag creates tags only, GitHub automatically creates releases from tags, release.yml triggers on release published event (reliable webhook pattern)

## [0.2.4] - 2025-11-02

**Fixed:**

- **Release Workflow Trigger:** Changed trigger from `release: [published]` to `release: [created, published]` to properly handle releases created via GitHub API (API-created releases emit `created` event, not `published`)

## [0.2.3] - 2025-11-02

**Fixed:**

- **Auto-Tag Workflow:** Added git user configuration for tag creation in GitHub Actions runner

## [0.2.2] - 2025-11-02

**Fixed:**

- **Auto-Tag Workflow:** Replaced deprecated `actions/create-release@v1` with `actions/github-script@v7` for proper git tag and GitHub Release creation
- **Workflow Trigger:** Added `workflow_dispatch` trigger to allow manual testing of release automation

## [0.2.1] - 2025-11-02

**Added:**

- **Version-Driven Release Automation:** Implemented `pyproject.toml` as single source of truth for version control
- **Auto-Tag Workflow:** New `auto-tag-on-main.yml` that automatically creates git tags and GitHub releases when version bumps on main
- **CHANGELOG Validation:** Release workflow validates CHANGELOG.md has been updated before creating release (prevents undocumented releases)
- **Dependabot Integration:** Automatic patch releases when Dependabot merges dependency updates with version bumps

**Changed:**

- **Release Process:** Simplified from complex tag-based triggers to clean version-driven automation
- **Release Documentation:** Updated CONTRIBUTING.md and copilot-instructions.md with complete release workflow

## [0.2.0] - 2025-11-02

**Added:**

- **Private Certificate Authority Support:** HTTPS connectivity with private/self-signed certificates via `TECHNITIUM_VERIFY_SSL=false` and `TECHNITIUM_CA_BUNDLE_FILE` environment variables
- **Documentation Excellence:** Comprehensive documentation audit and accuracy verification across 6 core docs (ARCHITECTURE.md, API.md, PERFORMANCE.md, MONITORING.md, DEVELOPMENT.md, CICD_SECURITY.md)
- **Mermaid Diagrams:** Converted 8 ASCII architecture diagrams to modern Mermaid format with enhanced clarity
- **Health Check Architecture:** Documented dual-port architecture (8888 for main API, 8080 for health checks on separate thread)
- **Rate Limiting Documentation:** Detailed 1000 req/min default rate limiting with token bucket algorithm and configurable burst
- **Kubernetes Deployment Guide:** Complete kubectl and Helm deployment examples with security best practices
- **Security Documentation:** Comprehensive security review, credential setup guide, and production checklist with private CA configuration
- **Helm Values Example:** Production-ready `helm/values-webhook-example.yaml` for ExternalDNS integration with private CA support
- **Structured Logging:** External-DNS compatible format applied to ALL logs including uvicorn (HTTP server), httpx (HTTP client), and application loggers (format: time="..." level=... module=... msg="...")
- **Test Infrastructure:** 176 comprehensive tests with 99% code coverage (933/941 lines)
- **CI/CD Pipeline Security:** 5 active security tools (Ruff, mypy, CodeQL, Trivy, Semgrep) with SARIF upload to GitHub Security tab
- **Nightly Chainguard Workflow:** Daily Python version check with automatic PR generation for base image updates
- **Build Provenance:** SLSA Level 3 reproducible builds with SBOM and attestation generation

**Changed:**

- **Port Configuration:** Clarified main API runs on port 8888, health checks on port 8080 (separate thread)
- **Chainguard Python:** Updated to Chainguard Python latest (3.13) with zero-CVE base image
- **CI/CD Tools:** Migrated from Bandit to Semgrep for pattern-based security scanning
- **Logging Format:** Structured logs unified across all sources (app, uvicorn, httpx) using External-DNS format with ISO 8601 timestamps and key-value pairs
- **Makefile:** Added `security` target to `make all` for comprehensive CI pipeline validation
- **Python Version:** datetime.utc → UTC import for Python 3.13+ compatibility
- **Docker Ports:** Updated `make docker-run` from port 3000 to 8888/8080
- **Dependabot Configuration:** Updated from Bandit to Semgrep for security scans

**Fixed:**

- **Logging Implementation:** Applied StructuredFormatter to uvicorn, httpx, and application loggers for consistent External-DNS format across all sources
- **Nightly Chainguard Workflow:** Fixed `/usr/bin/python: can't open file '//python'` error caused by Chainguard entrypoint doubling
- **SSL Certificate Handling:** Added intentional nosemgrep directive with justification for compatibility with self-signed certificates
- **Documentation Accuracy:** Corrected 50+ port references (3000 → 8888), removed fabricated features (HPA, non-existent env vars), verified all claims against implementation
- **API Response Format:** Clarified ExternalDNS webhook media type and endpoint behaviors across all docs
- **Health Check Documentation:** Corrected endpoint paths and port numbers in Kubernetes probe examples
- **Server Thread Exception Handling:** Changed from Exception to BaseException to properly handle SystemExit

**Security:**

- **Private CA Support:** Seamless HTTPS deployment with private certificate authorities (self-signed, internal PKI)
- **Semgrep Integration:** Multi-pattern security scanning for Python vulnerabilities
- **Error Sanitization:** Prevents password, token, and path disclosure in error responses to clients
- **Input Validation:** RFC 1035/1123 DNS name validation, IPv4/IPv6 address validation, TTL range enforcement
- **Rate Limiting:** Token bucket algorithm with configurable sustained rate (1000 req/min default)
- **Request Size Limits:** 1MB default payload size limit with HTTP 413 response on excess
- **Container Security:** Chainguard non-root user (UID 65532), read-only filesystem capable, multi-arch support (AMD64, ARM64)

**Documentation:**

- ✅ ARCHITECTURE.md - Mermaid diagrams, port/endpoint accuracy, logging format
- ✅ API.md - Complete endpoint reference, response formats, error handling
- ✅ PERFORMANCE.md - Async-first design, connection pooling, resource limits (100m-500m CPU, 128Mi-512Mi memory)
- ✅ MONITORING.md - Structured logging, health checks, troubleshooting guide
- ✅ DEVELOPMENT.md - Port 8888 main API + 8080 health, debugging config, project structure
- ✅ CICD_SECURITY.md - Accurate workflow table, security tools (CodeQL, Trivy, Semgrep), no false references
- ✅ CREDENTIALS_SETUP.md - Step-by-step Technitium user setup, permission requirements, Kubernetes secrets
- ✅ SECURITY.md - Semgrep scanning, no Bandit compatibility notes, security measures overview

**Test Coverage:**

- 176 comprehensive tests across all modules
- 99% code coverage (933/941 lines)
- pytest-asyncio for async test support
- pytest-mock for external call mocking
- Fixtures for test isolation and repeatability

**Performance & Reliability:**

- Async-first architecture with non-blocking I/O
- HTTP connection pooling to Technitium (httpx.AsyncClient)
- Graceful shutdown with signal handling (SIGTERM/SIGINT)
- Automatic token renewal (20-minute intervals)
- Exponential backoff retry logic for transient failures

## [0.1.0] - 2025-01-XX

**Added:**

- Initial release
- Basic ExternalDNS webhook functionality
- Technitium DNS integration

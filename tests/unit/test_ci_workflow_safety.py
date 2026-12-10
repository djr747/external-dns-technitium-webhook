from pathlib import Path

WORKFLOW = Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml"
SECURITY_WORKFLOW = Path(__file__).parents[2] / ".github" / "workflows" / "security.yml"
SCHEDULED_REBUILD_WORKFLOW = (
    Path(__file__).parents[2] / ".github" / "workflows" / "scheduled-rebuild.yml"
)
RELEASE_WORKFLOW = Path(__file__).parents[2] / ".github" / "workflows" / "release.yml"
HELM_EXAMPLE = Path(__file__).parents[2] / "helm" / "values-webhook-example.yaml"
INTEGRATION_HELM_VALUES = (
    Path(__file__).parents[2] / "tests" / "integration" / "helm" / "external-dns-values.yaml"
)
INTEGRATION_RUNNER = Path(__file__).parents[2] / "local-ci-setup" / "run-integration-tests.sh"


def test_ci_skips_push_jobs_only_when_the_branch_has_an_open_pr() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "  push:\n    branches:\n      - '**'" in workflow
    assert "  pull_request:\n    branches:\n      - '**'" in workflow
    assert "head=${GITHUB_REPOSITORY_OWNER}:${GITHUB_REF_NAME}" in workflow
    assert "needs.check-open-pr.outputs.should-run == 'true'" in workflow


def test_security_skips_push_jobs_only_when_the_branch_has_an_open_pr() -> None:
    workflow = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    assert "  push:\n    branches-ignore: [ main ]" in workflow
    assert "  pull_request:\n    branches:\n      - '**'" in workflow
    assert "head=${GITHUB_REPOSITORY_OWNER}:${GITHUB_REF_NAME}" in workflow
    assert "needs.check-open-pr.outputs.should-run == 'true'" in workflow


def test_security_workflow_uses_one_codeql_action_revision() -> None:
    workflow = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    codeql_lines = [line for line in workflow.splitlines() if "uses: github/codeql-action/" in line]
    revisions = {line.split("@", 1)[1].split()[0] for line in codeql_lines if "@" in line}
    versions = {line.rsplit("#", 1)[1].strip() for line in codeql_lines if "#" in line}

    assert codeql_lines
    assert len(revisions) == 1
    assert len(versions) == 1


def test_snyk_python_scan_uses_the_committed_lock_with_supported_cli() -> None:
    workflow = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    assert "uses: snyk/actions/setup@9adf32b1121593767fc3c057af55b55db032dc04" in workflow
    assert "scripts/pylock_to_requirements.py pylock.toml snyk-requirements.txt" in workflow
    assert "python -m pip install --only-binary=:all: -r snyk-requirements.txt" in workflow
    assert "snyk test --org=djr747 --file=snyk-requirements.txt --package-manager=pip" in workflow
    assert "--remote-repo-url=${{ github.server_url }}/${{ github.repository }}" in workflow
    assert "uses: snyk/actions/python@" not in workflow


def test_snyk_monitor_reads_outputs_from_declared_dependencies() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    assert "needs: [check-for-updates, rebuild-image]" in workflow
    assert (
        "needs.check-for-updates.outputs.rebuild-needed == 'true'"
        " && needs.rebuild-image.result == 'success'"
    ) in workflow


def test_scheduled_rebuild_uses_snyk_native_copa_and_tests_before_promotion() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    assert "--scanner native" in workflow
    assert "copa --version" in workflow
    assert "copa version" not in workflow
    assert "scripts/snyk_to_copa.py" in workflow
    assert "snyk-final-amd64.json" in workflow
    assert "snyk-final-arm64.json" in workflow
    assert "trivy" not in workflow.lower()

    gate = workflow.index("- name: Enforce final Snyk fixable high/critical gate")
    integration = workflow.index("bash local-ci-setup/run-integration-tests.sh")
    promotion = workflow.index("- name: Promote tested image tags")
    assert gate < integration < promotion


def test_scheduled_rebuild_fails_closed_on_invalid_final_snyk_reports() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    gate = workflow.split("- name: Enforce final Snyk fixable high/critical gate", 1)[1]
    validation = gate.split("FIX=", 1)[0]

    assert "for REPORT in snyk-final-amd64.json snyk-final-arm64.json" in validation
    assert '.vulnerabilities | type == "array"' in validation
    assert ".error? == null" in validation
    assert "refusing to promote an unverified image" in validation


def test_scheduled_rebuild_attests_tested_image_before_tag_promotion() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    sbom = workflow.index("- name: Generate SBOM for tested image")
    provenance = workflow.index("- name: Attest tested image provenance")
    sbom_attestation = workflow.index("- name: Attest tested image SBOM")
    promotion = workflow.index("- name: Promote tested image tags")
    assert sbom < provenance < promotion
    assert sbom_attestation < promotion


def test_scheduled_rebuild_reads_base_digest_from_buildx_manifest() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    assert "docker buildx imagetools inspect dhi.io/python:3.14-debian13" in workflow
    assert "--format '{{json .Manifest}}' | jq -er '.digest'" in workflow
    assert "^sha256:[0-9a-f]{64}$" in workflow


def test_scheduled_rebuild_only_opens_issue_for_a_positive_critical_count() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    issue_step = workflow[workflow.index("- name: Create issue if critical findings remain") :]
    condition = issue_step.split("\n        uses:", maxsplit=1)[0]

    assert "steps.vuln-check.outputs.critical != ''" in condition
    assert "fromJSON(steps.vuln-check.outputs.critical) > 0" in condition


def test_manual_rebuild_uses_selected_commit_without_promoting_non_main_images() -> None:
    workflow = SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8")
    assert "ref: ${{ github.sha }}" in workflow
    assert "ref: main" not in workflow

    promote_step = workflow[workflow.index("- name: Promote tested image tags") :].split(
        "- name: Create issue if critical findings remain", maxsplit=1
    )[0]
    assert "if: github.ref == 'refs/heads/main'" in promote_step

    monitor_job = workflow[workflow.index("  snyk-monitor:") :]
    assert "github.ref == 'refs/heads/main'" in monitor_job


def test_integration_runner_exposes_webhook_and_exports_webhook_url() -> None:
    runner = INTEGRATION_RUNNER.read_text(encoding="utf-8")
    assert '"${WEBHOOK_FORWARD_PORT}:8888"' in runner
    assert 'WEBHOOK_URL="http://localhost:${WEBHOOK_FORWARD_PORT}"' in runner
    assert "export WEBHOOK_URL" in runner
    assert 'wait_for_forward "$WEBHOOK_URL/"' in runner


def test_external_dns_v023_helm_values_are_explicit_and_supported() -> None:
    expected = [
        "A",
        "AAAA",
        "NS",
        "CNAME",
        "PTR",
        "MX",
        "TXT",
        "SRV",
        "NAPTR",
        "DNAME",
        "TLSA",
        "ANAME",
        "CAA",
        "URI",
        "SSHFP",
        "SVCB",
        "HTTPS",
    ]
    for values_path in (HELM_EXAMPLE, INTEGRATION_HELM_VALUES):
        values = values_path.read_text(encoding="utf-8")
        assert "annotationPrefix: external-dns.kubernetes.io/" in values
        assert "policy: sync" in values
        assert "managedRecordTypes:" in values
        start = values.index("managedRecordTypes:")
        end = values.find("\nprovider:", start)
        managed_types = values[start : end if end != -1 else None]
        assert all(f"  - {record_type}" in managed_types for record_type in expected)
        assert "imagePullPolicy:" not in managed_types


def test_v023_controller_chart_and_ga_annotations_are_used() -> None:
    ci = WORKFLOW.read_text(encoding="utf-8")
    integration_path = (
        Path(__file__).parents[2] / "tests" / "integration" / "test_webhook_integration.py"
    )
    integration = integration_path.read_text(encoding="utf-8")
    assert "external-dns/external-dns --version 1.22.0" in ci
    values = INTEGRATION_HELM_VALUES.read_text(encoding="utf-8")
    assert "tag: v0.23.0" in values
    assert "external-dns.alpha.kubernetes.io/" not in integration


def test_snyk_container_reports_reach_json_gate_after_scan_errors() -> None:
    normalizer = Path(__file__).parents[2] / "scripts" / "normalize_sarif.py"
    assert "security-severity" in normalizer.read_text(encoding="utf-8")
    for workflow_path in (SECURITY_WORKFLOW, SCHEDULED_REBUILD_WORKFLOW, RELEASE_WORKFLOW):
        workflow = workflow_path.read_text(encoding="utf-8")
        assert "Normalize Snyk" in workflow
        assert "continue-on-error: true" in workflow
        assert "high/critical" in workflow
        assert "exit 1" in workflow


def test_snyk_sarif_normalization_is_shared_across_workflows() -> None:
    for workflow_path in (SECURITY_WORKFLOW, SCHEDULED_REBUILD_WORKFLOW, RELEASE_WORKFLOW):
        workflow = workflow_path.read_text(encoding="utf-8")
        assert "scripts/normalize_sarif.py" in workflow


def test_snyk_pr_gate_fails_closed_when_report_is_missing_or_invalid() -> None:
    security = SECURITY_WORKFLOW.read_text(encoding="utf-8")
    gate = security.split("- name: Fail on HIGH or CRITICAL Snyk vulnerabilities", 1)[1]
    gate = gate.split("\n      - name:", 1)[0]

    assert "if [ ! -s snyk-container.json ]" in gate
    assert "no vulnerabilities array" in gate
    assert "exit 1" in gate
    assert "exit 0" not in gate


def test_scheduled_rebuild_is_limited_to_main_or_manual_develop() -> None:
    workflow = " ".join(SCHEDULED_REBUILD_WORKFLOW.read_text(encoding="utf-8").split())
    allowed_branches = "github.ref == 'refs/heads/main' || (github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/develop')"

    assert workflow.count(allowed_branches) == 2


def test_release_readiness_job_validates_version_bump_pull_requests() -> None:
    ci = WORKFLOW.read_text(encoding="utf-8")
    assert "  release-readiness:\n" in ci
    assert "if: github.event_name == 'pull_request' && github.base_ref == 'main'" in ci
    # Only pull requests that change the version are release candidates; on
    # main the current version's tag already exists, so validating every pull
    # request would fail all of them.
    assert "BASE_REF: ${{ github.base_ref }}" in ci
    assert 'git fetch --no-tags --quiet origin "$BASE_REF"' in ci
    assert "BASE_VERSION" in ci
    assert "not a release pull request, skipping release validation" in ci
    assert "::error::pyproject.toml version" in ci
    assert "::error::CHANGELOG.md has no unique, non-empty section" in ci
    assert "::error::tag v" in ci


def test_release_workflow_is_release_only_and_never_runs_on_pull_requests() -> None:
    release = RELEASE_WORKFLOW.read_text(encoding="utf-8")
    assert "pull_request:" not in release
    assert "  release-readiness:\n" not in release
    # the release pipeline itself must not run on pull_request events
    assert "if: github.event_name != 'pull_request'" in release


def test_release_snyk_gate_has_no_zlib_exception() -> None:
    release = RELEASE_WORKFLOW.read_text(encoding="utf-8")
    assert "SNYK-WOLFILATEST-ZLIB-19698962" not in release
    assert "CVE-2026-85091" not in release
    assert "1.3.2-r7" not in release


def _integration_step() -> str:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    marker = "pytest tests/integration/test_webhook_integration.py"
    start = workflow.index(marker)
    return workflow[max(0, workflow.rfind("      - name:", 0, start)) :]


def test_integration_workflow_fails_on_pipeline_http_and_pytest_warning_errors() -> None:
    integration = _integration_step()
    assert "set -o pipefail" in integration
    assert "--fail-with-body" in integration
    assert "-W error" in integration


def test_integration_workflow_rejects_skipped_tests() -> None:
    integration = _integration_step()
    assert "--junitxml=/tmp/integration-junit.xml" in integration
    assert "unexpected skipped integration test" in integration


def test_integration_workflow_jq_filter_uses_unescaped_empty_string() -> None:
    bad_escape = chr(92) + chr(34) + chr(92) + chr(34)
    assert bad_escape not in WORKFLOW.read_text()


def test_integration_workflow_pytest_command_has_no_literal_newline_argument() -> None:
    integration = _integration_step()
    literal_newline_escape = chr(92) + "n"
    assert literal_newline_escape not in integration


def test_dockerfile_does_not_use_root_user() -> None:
    dockerfile = Path(__file__).parents[2] / "Dockerfile"
    assert "USER root" not in dockerfile.read_text()


def test_integration_workflow_pytest_invocation_has_no_shell_continuation() -> None:
    integration = _integration_step()
    pytest_lines = [
        line for line in integration.splitlines() if "test_webhook_integration.py" in line
    ]
    assert len(pytest_lines) == 1
    assert chr(92) not in pytest_lines[0]


def test_pending_pod_diagnostics_handles_missing_container_statuses() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml").read_text()
    assert "(.status.containerStatuses // [])[]" in workflow


def test_external_dns_readiness_requires_pod_ready_condition() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml").read_text()
    assert "POD_READY=" in workflow
    assert '[ "$POD_READY" = "True" ]' in workflow


def test_external_dns_timeout_captures_per_container_logs() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml").read_text()
    timeout = workflow.index("ERROR: ExternalDNS pod did not become ready after 160s.")
    assert "capture_external_dns_diagnostics()" in workflow
    assert "capture_external_dns_diagnostics" in workflow[timeout:]


def test_integration_pytest_reports_skip_reasons() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml").read_text()
    integration_command = next(
        line
        for line in workflow.splitlines()
        if "pytest tests/integration/test_webhook_integration.py" in line
    )
    assert "-rs" in integration_command.split()


def test_integration_failure_emits_buffered_container_diagnostics() -> None:
    workflow = (Path(__file__).parents[2] / ".github" / "workflows" / "ci.yml").read_text()
    assert "emit_integration_failure_diagnostics()" in workflow
    assert "tail -n 2000 /tmp/external-dns.log || true" in workflow
    assert "tail -n 2000 /tmp/webhook.log || true" in workflow
    assert "tail -n 200 /tmp/technitium-tls-port-forward.log || true" in workflow
    assert "emit_integration_failure_diagnostics" in workflow.split("trap ", 1)[1]

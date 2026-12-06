# AURA — Continuous Integration

**Roadmap:** M03 — Development Environment and Infrastructure
**Task:** TASK 20 — Set Up GitHub Actions CI Pipeline
**Status:** Initial validation and build workflow

## Workflow

`.github/workflows/ci.yml` runs for pushes, pull requests, and manual dispatches. It uses read-only repository permissions and runs on a pinned Ubuntu 24.04 GitHub-hosted runner.

The job installs Python 3.13 and the exact uv version used by the project image, installs dependencies from the committed `uv.lock`, checks Ruff linting and formatting, runs pytest when Python test files are present, and builds the runtime Docker image. There are no test files yet; the workflow reports a notice and begins running pytest automatically once tests are added.

The workflow does not publish images or deploy. It needs no application credentials or repository secrets. Image publication and deployment can be added when a registry and release process are selected.

## Local equivalent

From the repository root, run the same checks before pushing a change:

```shell
uv sync --locked
uv run ruff check .
uv run ruff format --check .
docker build --pull --tag aura-api:local --target runtime .
```

Run `uv run pytest` once Python test files have been added. Until then, CI skips only that step and still performs lint, formatting, dependency-lock, and image-build checks.

## Workflow maintenance

- Keep third-party actions pinned to full commit SHAs and include the release tag as a comment.
- Update the pinned uv version alongside the project toolchain and Docker build configuration.
- Do not add credentials to workflow YAML. Use repository/environment secrets only when a future publishing or deployment job requires them.
- Review GitHub Actions annotations and logs before merging; do not print resolved Compose configuration or runtime secret values.

## References

- [GitHub Actions security hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [Using uv in GitHub Actions](https://docs.astral.sh/uv/guides/integration/github/)

---

**Deliverable:** GitHub Actions CI Workflow
**Roadmap Task:** M03 — TASK 20

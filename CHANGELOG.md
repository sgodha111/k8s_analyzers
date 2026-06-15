# Changelog

All notable project changes will be tracked in this file.

## [1.0.0] - 2026-06-12

### Added

- Initial Django application: **K8s LogPilot**.
- Local upload page for Kubernetes logs, events, manifests, support bundles, and other files.
- File extraction for plain text, gzip, zip, and binary-like inputs with printable strings.
- Local Kubernetes analysis rules for CrashLoopBackOff, ImagePullBackOff, OOMKilled, scheduling, probes, RBAC, networking, DNS, TLS, storage, YAML validation, admission policy, node health, and generic errors.
- Results view with severity, confidence, evidence lines, detected log levels, metadata, next steps, and suggested `kubectl` commands.
- Clear Analysis button to reset the result screen.
- Sample system-test log file at `sample_logs/k8s_failure_sample.log`.
- One-command local startup script: `./run_local.sh`.
- Project documentation and version tracking.
- System-test sample result route at `/system-test/sample-result/`.
- System integration screenshot report in DOCX and PDF formats.
- Browser screenshots for initial, result, findings, and reset states under `docs/screenshots/`.
- Docker containerization with `Dockerfile`, `.dockerignore`, and `scripts/docker_build_push.sh`.
- Runtime environment support for container hostnames, debug mode, secret key, CSRF origins, and SQLite path.
- Fixed container static asset serving with WhiteNoise and build-time `collectstatic` so the styled UI loads when running with Docker.

### Notes

- Uploaded files are processed locally and are not saved.
- The first release uses a local Kubernetes ruleset. A future release can add an external AI model backend if needed.

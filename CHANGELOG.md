# Changelog

All notable project changes will be tracked in this file.

## [1.0.0] - 2026-06-12

### Added

- Initial Django application: **Log Analysis by Shubham**.
- Local upload page for Kubernetes logs, events, manifests, support bundles, and other files.
- File extraction for plain text, gzip, zip, and binary-like inputs with printable strings.
- Local Kubernetes analysis rules for CrashLoopBackOff, ImagePullBackOff, OOMKilled, scheduling, probes, RBAC, networking, DNS, TLS, storage, YAML validation, admission policy, node health, and generic errors.
- Results view with severity, confidence, evidence lines, detected log levels, metadata, next steps, and suggested `kubectl` commands.
- Clear Analysis button to reset the result screen.
- Sample system-test log file at `sample_logs/k8s_failure_sample.log`.
- One-command local startup script: `./run_local.sh`.
- Project documentation and version tracking.

### Notes

- Uploaded files are processed locally and are not saved.
- The first release uses a local Kubernetes ruleset. A future release can add an external AI model backend if needed.

# K8s LogPilot

Version: `1.0.0`

A local Django application for uploading Kubernetes logs, events, manifests, or support bundles and getting an issue-focused analysis.

## What This App Does

- Lets a user upload a file from the browser.
- Accepts any file type up to 25 MB.
- Extracts readable text from plain text, gzip, zip, and binary-like files.
- Uses a local Kubernetes analysis ruleset to identify likely issues.
- Displays severity, confidence, evidence lines, next steps, and suggested `kubectl` commands.
- Lets the user clear the result and return the screen to the original state.
- Processes files locally and does not save uploaded files.

## Quick Start Later

After the project is already on your machine, run this one command from the project folder:

```bash
./run_local.sh
```

Then open:

```text
http://127.0.0.1:8000/
```

The script will:

1. Create `.venv` if it does not exist.
2. Install packages from `requirements.txt`.
3. Apply Django migrations.
4. Start the local Django server.

## First-Time Setup

Use these steps if you want to run everything manually.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload
```

Open:

```text
http://127.0.0.1:8000/
```

## Run On A Different Port

Use environment variables with the startup script:

```bash
PORT=8010 ./run_local.sh
```

Then open:

```text
http://127.0.0.1:8010/
```

## System Testing With Sample Log

A sample Kubernetes failure log is included here:

```text
sample_logs/k8s_failure_sample.log
```

Testing steps:

1. Start the app with `./run_local.sh`.
2. Open `http://127.0.0.1:8000/`.
3. Click **Choose a file**.
4. Select `sample_logs/k8s_failure_sample.log`.
5. Optionally type context such as `payments namespace system test`.
6. Click **Analyze**.
7. Confirm the result shows findings such as CrashLoopBackOff, ImagePullBackOff, OOMKilled, failed probes, scheduling issues, RBAC errors, storage problems, and YAML validation issues.
8. Click **Clear Analysis**.
9. Confirm the screen returns to **Ready for analysis**.

## Step-By-Step Application Flow

1. The browser loads the home page from `analyzer.views.index`.
2. Django renders `analyzer/templates/analyzer/index.html`.
3. The user selects a log file and clicks **Analyze**.
4. The upload form is validated by `analyzer.forms.LogUploadForm`.
5. The uploaded file is passed to `analyzer.services.analyze_uploaded_file`.
6. The analyzer reads the file in memory.
7. The analyzer extracts readable text from plain text, gzip, zip, or binary-like content.
8. Each Kubernetes rule checks the extracted text for known issue patterns.
9. Matching rules become findings with severity, confidence, evidence lines, next steps, and commands.
10. Django renders the result on the same page.
11. Clicking **Clear Analysis** sends a normal `GET /` request.
12. The page reloads with no result data and returns to the original blank state.

## Important Files

```text
manage.py
```

Starts Django commands such as `runserver`, `migrate`, and `test`.

```text
log_analysis_site/settings.py
```

Main Django settings file. It enables the `analyzer` app, local host access, SQLite, templates, static files, and upload size limits.

```text
log_analysis_site/urls.py
```

Routes `/` to the analyzer app and `/admin/` to Django admin.

```text
analyzer/forms.py
```

Defines the upload form, validates the uploaded file, and limits uploads to 25 MB.

```text
analyzer/views.py
```

Handles the home page. It accepts uploads, calls the analyzer service, and sends results to the template.

```text
analyzer/services.py
```

Contains the local Kubernetes analysis engine. This file extracts text, applies issue-detection rules, builds findings, counts severity and log levels, and returns structured result data.

```text
analyzer/templates/analyzer/index.html
```

Main HTML page for the upload area, result area, findings, suggested commands, and Clear Analysis button.

```text
analyzer/static/analyzer/styles.css
```

Main styling for the local web interface.

```text
analyzer/static/analyzer/app.js
```

Small browser script that updates the selected file name and drag/drop visual state.

```text
analyzer/tests.py
```

Automated tests for the analyzer service, upload flow, and clear/reset behavior.

```text
run_local.sh
```

One-command local startup script.

```text
CHANGELOG.md
```

Tracks project changes by version. Current release starts at `1.0.0`.

```text
VERSION
```

Stores the current application version.

## How The Analyzer Works

The analyzer uses local rules in `analyzer/services.py`. Each rule contains:

- A rule ID.
- A title shown to the user.
- A category.
- A severity level.
- Search patterns.
- A short explanation.
- Next steps.
- Suggested `kubectl` commands.

When a file is uploaded, the analyzer:

1. Reads the uploaded bytes.
2. Detects whether the file is plain, gzip, zip, or binary-like.
3. Extracts readable text.
4. Scans each line against Kubernetes issue patterns.
5. Stores up to six evidence lines for each finding.
6. Sorts findings by severity and occurrence count.
7. Builds the final result shown in the UI.

## Current Kubernetes Issue Coverage

- CrashLoopBackOff and restart backoff.
- ImagePullBackOff and image pull failures.
- OOMKilled and exit code 137.
- FailedScheduling and insufficient resources.
- Liveness, readiness, and startup probe failures.
- Missing ConfigMaps, Secrets, and container config errors.
- RBAC forbidden or unauthorized errors.
- Network connection errors and timeouts.
- TLS certificate errors.
- Persistent volume and mount failures.
- Node health issues.
- DNS/CoreDNS problems.
- YAML and manifest validation errors.
- Admission controller, quota, and policy denials.
- Generic fatal, panic, error, exception, failed, and traceback signals.

## Project Guide Files

The v1.0.0 project guide explains the code flow, startup process, analyzer internals, system test checklist, and change tracking approach.

```text
docs/K8s_LogPilot_v1.0.0_Guide.docx
docs/K8s_LogPilot_v1.0.0_Guide.pdf
```

## System Integration Screenshots

The v1.0.0 system integration report contains screenshots for the initial screen, sample-log analysis output, findings evidence, and clear/reset state.

```text
docs/K8s_LogPilot_System_Integration_v1.0.0.docx
docs/K8s_LogPilot_System_Integration_v1.0.0.pdf
docs/screenshots/
```

The screenshot result page uses this local system-test route, which renders the bundled sample log through the same analyzer service:

```text
http://127.0.0.1:8000/system-test/sample-result/
```

## Run Tests

```bash
.venv/bin/python manage.py test
```

Run Django checks:

```bash
.venv/bin/python manage.py check
```

## Docker Container

The Docker image name uses the registry-safe form of the product name:

```text
k8s-logpilot
```

Build locally:

```bash
docker build -t k8s-logpilot:1.0.0 -t k8s-logpilot:latest .
```

The image runs `collectstatic` during build and uses WhiteNoise so the CSS and JavaScript are served correctly when `DJANGO_DEBUG=0`.

Run locally:

```bash
docker run --rm -p 8000:8000 k8s-logpilot:latest
```

Open:

```text
http://127.0.0.1:8000/
```

Push to Docker Hub:

```bash
docker login
DOCKERHUB_USERNAME=<your-dockerhub-username> ./scripts/docker_build_push.sh
```

The push script publishes:

```text
<your-dockerhub-username>/k8s-logpilot:1.0.0
<your-dockerhub-username>/k8s-logpilot:latest
```

## Version And Change Tracking

This project starts at version `1.0.0`.

For future changes:

1. Update `VERSION` when a new version is ready.
2. Add a new section to `CHANGELOG.md`.
3. Use semantic versioning:
   - Patch change: `1.0.1` for small fixes.
   - Minor change: `1.1.0` for new features that do not break existing usage.
   - Major change: `2.0.0` for large changes or breaking behavior.
4. Keep the newest changelog section at the top.

## Troubleshooting

If port `8000` is busy:

```bash
PORT=8010 ./run_local.sh
```

If dependencies are missing:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

If the database has not been created:

```bash
.venv/bin/python manage.py migrate
```

If the browser does not show new template or CSS changes, refresh the page.

## Project Layout

```text
analyzer/
  forms.py
  services.py
  static/analyzer/
  templates/analyzer/
  tests.py
docs/
log_analysis_site/
sample_logs/
CHANGELOG.md
README.md
VERSION
manage.py
requirements.txt
run_local.sh
```

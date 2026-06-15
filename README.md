# K8s LogPilot

Version: `1.0.0`

K8s LogPilot is a local Kubernetes log analysis dashboard. It lets a user upload logs, event output, manifests, or support bundles and then highlights likely Kubernetes issues with evidence, severity, confidence, next steps, and useful `kubectl` commands.

The app is designed for local troubleshooting. Uploaded files are processed in memory by the local Django app and are not saved.

## What You Get

- Browser-based upload dashboard.
- Local Kubernetes issue analysis.
- Evidence lines from the uploaded file.
- Severity and confidence summary.
- Suggested next steps and `kubectl` commands.
- Sample log for system testing.
- Docker support for simple local runs.
- Python virtual environment support for development.

## Dashboard Overview

The dashboard has two main areas.

### Upload Panel

Use this panel to:

- Choose a log, manifest, event output, zip bundle, gzip file, or other file.
- Add optional context such as namespace, pod name, deployment name, or cluster symptom.
- Start analysis by clicking **Analyze**.

### Result Panel

After analysis, this panel shows:

- Top suspected issue.
- Severity and confidence.
- File metadata.
- Log level counts.
- Matching Kubernetes findings.
- Evidence lines from the uploaded file.
- Next steps for investigation.
- Suggested `kubectl` commands.
- **Clear Analysis** button to return to the blank screen.

## Issues Currently Detected

K8s LogPilot can detect common Kubernetes signals such as:

- `CrashLoopBackOff`
- `ImagePullBackOff`
- `ErrImagePull`
- `OOMKilled`
- `FailedScheduling`
- Liveness, readiness, and startup probe failures
- Missing ConfigMaps or Secrets
- RBAC forbidden or unauthorized errors
- DNS and CoreDNS issues
- Network timeouts and connection failures
- TLS certificate errors
- Persistent volume and mount failures
- Node pressure and node readiness issues
- YAML or manifest validation errors
- Admission webhook, quota, and policy denials
- Generic application errors such as `ERROR`, `FATAL`, `PANIC`, exceptions, and tracebacks

## Quick Start For New Users

Choose one path:

- Use Docker if you only want to run the dashboard.
- Use Python local installation if you want to change the Django code.
- Use Docker Hub if a published image is available in your Docker Hub account.

You need one copy of this project first. Get it by cloning the Git repository, downloading the project ZIP, or copying the project folder to your machine.

If using Git:

```bash
git clone <repository-url>
cd "<repository-folder>"
```

If using a ZIP:

```bash
unzip <downloaded-file>.zip
cd "<unzipped-folder>"
```

## Recommended Installation: Docker

Docker is the easiest way for a new user to run the app.

### Step 1: Install Docker

Install Docker Desktop:

```text
https://www.docker.com/products/docker-desktop/
```

After installation, start Docker Desktop.

Check Docker:

```bash
docker version
```

### Step 2: Go To The Project Folder

```bash
cd "/path/to/K8s LogPilot project"
```

Example:

```bash
cd "/Users/shubham.godha/Documents/Github/K8s/Qwen Installation and Basic configuration."
```

### Step 3: Build The Image From Source

```bash
docker build -t k8s-logpilot:1.0.0 -t k8s-logpilot:latest .
```

The Docker image collects static files during build and uses WhiteNoise so the CSS and JavaScript load correctly when the app runs in a container.

### Step 4: Run The Container

```bash
docker run --rm --name k8s-logpilot -p 8000:8000 k8s-logpilot:latest
```

This forwards local port `8000` to container port `8000`.

Open:

```text
http://127.0.0.1:8000/
```

### Step 5: Test With Sample Data

Open the sample result page:

```text
http://127.0.0.1:8000/system-test/sample-result/
```

Or upload this sample file manually:

```text
sample_logs/k8s_failure_sample.log
```

Expected result:

- Top issue: container repeatedly restarting.
- Severity: critical.
- Findings include CrashLoopBackOff, OOMKilled, image pull, probe, scheduling, RBAC, storage, and YAML validation signals.

### Step 6: Stop The Container

Press `CTRL+C` in the terminal running Docker.

If the container is running in the background:

```bash
docker stop k8s-logpilot
```

## Run From Docker Hub

If the image is already published to Docker Hub, a new user can run it without building from source.

Pull the image:

```bash
docker pull <your-dockerhub-username>/k8s-logpilot:latest
```

Run the image:

```bash
docker run --rm --name k8s-logpilot -p 8000:8000 <your-dockerhub-username>/k8s-logpilot:latest
```

Open:

```text
http://127.0.0.1:8000/
```

## Run On Another Port

If port `8000` is already in use, map a different local port:

```bash
docker run --rm --name k8s-logpilot -p 8080:8000 k8s-logpilot:latest
```

Open:

```text
http://127.0.0.1:8080/
```

## Python Local Installation

Use this option if you want to run or modify the Django source directly.

### Step 1: Install Python

Use Python 3.9 or newer.

Check Python:

```bash
python3 --version
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv .venv
```

### Step 3: Install Dependencies

```bash
.venv/bin/python -m pip install -r requirements.txt
```

### Step 4: Apply Database Migrations

```bash
.venv/bin/python manage.py migrate
```

### Step 5: Start The App

```bash
.venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload
```

Open:

```text
http://127.0.0.1:8000/
```

## One-Command Local Start

After dependencies are available, you can use:

```bash
./run_local.sh
```

This script:

1. Creates `.venv` if needed.
2. Installs dependencies.
3. Applies migrations.
4. Starts the Django server.

Use another port:

```bash
PORT=8010 ./run_local.sh
```

## Docker Hub Push

Login:

```bash
docker login
```

Push to your Docker Hub account:

```bash
DOCKERHUB_USERNAME=<your-dockerhub-username> ./scripts/docker_build_push.sh
```

This publishes:

```text
<your-dockerhub-username>/k8s-logpilot:1.0.0
<your-dockerhub-username>/k8s-logpilot:latest
```

## Useful Environment Variables

The container supports these variables:

```text
DJANGO_DEBUG
DJANGO_ALLOWED_HOSTS
DJANGO_CSRF_TRUSTED_ORIGINS
DJANGO_SECRET_KEY
SQLITE_PATH
```

Example:

```bash
docker run --rm --name k8s-logpilot \
  -p 8000:8000 \
  -e DJANGO_DEBUG=0 \
  -e DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost \
  k8s-logpilot:latest
```

## Run Tests

```bash
.venv/bin/python manage.py check
.venv/bin/python manage.py test
```

## Troubleshooting

### Page Looks Like Plain HTML

This usually means static CSS did not load.

Check:

```bash
curl http://127.0.0.1:8000/static/analyzer/styles.css
```

Expected: HTTP `200`.

If running Docker, rebuild the image:

```bash
docker build -t k8s-logpilot:1.0.0 -t k8s-logpilot:latest .
docker stop k8s-logpilot
docker run --rm --name k8s-logpilot -p 8000:8000 k8s-logpilot:latest
```

Hard-refresh the browser:

```text
Cmd + Shift + R
```

### Port Is Already In Use

Use another local port:

```bash
docker run --rm --name k8s-logpilot -p 8080:8000 k8s-logpilot:latest
```

### Docker Cannot Connect

Make sure Docker Desktop is running:

```bash
docker version
```

### Dependencies Fail To Install

Retry:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

## Documentation Files

Project guide:

```text
docs/K8s_LogPilot_v1.0.0_Guide.docx
docs/K8s_LogPilot_v1.0.0_Guide.pdf
```

System integration report:

```text
docs/K8s_LogPilot_System_Integration_v1.0.0.docx
docs/K8s_LogPilot_System_Integration_v1.0.0.pdf
docs/screenshots/
```

Archived README:

```text
archive/README_1.0.0_archived_2026-06-15.md
```

## Limitations And Cons

K8s LogPilot is useful for quick triage, but it has important limitations.

- It is rule-based in version `1.0.0`; it does not yet use a live LLM or external AI model.
- It suggests likely issues, but it does not prove root cause.
- It should not replace manual investigation by an engineer.
- It does not connect directly to a Kubernetes cluster.
- It does not run `kubectl` commands automatically.
- It does not store analysis history.
- It does not include login, authentication, or multi-user access.
- It uses SQLite for local app data, which is fine for local use but not ideal for shared production deployments.
- File extraction is best for readable logs, text, gzip, zip, and printable strings from binary-like files.
- Some formats such as screenshots, PDFs, or proprietary binary bundles may not produce useful text.
- Very large files are limited to 25 MB by default.
- The analyzer may miss custom application failures that do not match the current ruleset.
- The analyzer may show multiple findings from one noisy log file; human judgment is still needed to prioritize.
- The Docker container uses Django's built-in development server for local use, not a production-grade WSGI server.

## Good Use Cases

- Local Kubernetes troubleshooting.
- Support triage.
- Incident review preparation.
- Junior engineer enablement.
- Fast review of `kubectl describe`, `kubectl logs`, and event dumps.
- Demo or internal tooling proof of concept.

## Not Recommended For

- Public internet exposure without additional hardening.
- Production multi-user deployments without authentication and a production WSGI server.
- Regulated data workflows without security review.
- Automated remediation without engineer review.

## Project Layout

```text
analyzer/
  forms.py
  services.py
  static/analyzer/
  templates/analyzer/
  tests.py
archive/
docs/
log_analysis_site/
sample_logs/
scripts/
CHANGELOG.md
Dockerfile
README.md
VERSION
manage.py
requirements.txt
run_local.sh
```

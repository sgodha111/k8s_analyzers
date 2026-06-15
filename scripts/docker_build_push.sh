#!/usr/bin/env bash
set -euo pipefail

APP_NAME="k8s-logpilot"
VERSION="$(cat VERSION)"
DOCKERHUB_USERNAME="${DOCKERHUB_USERNAME:-}"

if [ -z "$DOCKERHUB_USERNAME" ]; then
    echo "Set DOCKERHUB_USERNAME before running this script."
    echo "Example: DOCKERHUB_USERNAME=your-dockerhub-user ./scripts/docker_build_push.sh"
    exit 1
fi

IMAGE="${DOCKERHUB_USERNAME}/${APP_NAME}"

docker build \
    --tag "${IMAGE}:${VERSION}" \
    --tag "${IMAGE}:latest" \
    .

docker push "${IMAGE}:${VERSION}"
docker push "${IMAGE}:latest"

echo "Pushed ${IMAGE}:${VERSION} and ${IMAGE}:latest"

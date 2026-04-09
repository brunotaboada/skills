#!/usr/bin/env bash
# Build and optionally scan a Java Docker image.
# Usage: ./build_image.sh --name my-service --tag 0.1.0 [--scan] [--push]

set -euo pipefail

NAME=""
TAG="latest"
DOCKERFILE="Dockerfile"
CONTEXT="."
SCAN=false
PUSH=false
REGISTRY=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --name)     NAME="$2"; shift 2;;
        --tag)      TAG="$2"; shift 2;;
        --file)     DOCKERFILE="$2"; shift 2;;
        --context)  CONTEXT="$2"; shift 2;;
        --scan)     SCAN=true; shift;;
        --push)     PUSH=true; shift;;
        --registry) REGISTRY="$2"; shift 2;;
        *) echo "Unknown option: $1"; exit 1;;
    esac
done

if [[ -z "$NAME" ]]; then
    echo "Error: --name is required"
    echo "Usage: $0 --name my-service --tag 0.1.0 [--scan] [--push] [--registry ghcr.io/org]"
    exit 1
fi

IMAGE_NAME="${REGISTRY:+${REGISTRY}/}${NAME}:${TAG}"

echo "=== Building Docker Image ==="
echo "Image: $IMAGE_NAME"
echo "Dockerfile: $DOCKERFILE"
echo "Context: $CONTEXT"
echo ""

# Build
docker build \
    -f "$DOCKERFILE" \
    -t "$IMAGE_NAME" \
    --build-arg BUILDKIT_INLINE_CACHE=1 \
    --label "org.opencontainers.image.version=$TAG" \
    --label "org.opencontainers.image.created=$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    "$CONTEXT"

echo ""
echo "Image built: $IMAGE_NAME"
echo "Image size: $(docker image inspect "$IMAGE_NAME" --format='{{.Size}}' | numfmt --to=iec 2>/dev/null || docker image inspect "$IMAGE_NAME" --format='{{.Size}}')"

# Scan
if $SCAN; then
    echo ""
    echo "=== Security Scan ==="
    if command -v trivy &>/dev/null; then
        trivy image --severity HIGH,CRITICAL "$IMAGE_NAME"
    elif command -v grype &>/dev/null; then
        grype "$IMAGE_NAME" --only-fixed --fail-on high
    else
        echo "WARN: No scanner found. Install trivy or grype."
    fi
fi

# Push
if $PUSH; then
    echo ""
    echo "=== Pushing Image ==="
    docker push "$IMAGE_NAME"
    echo "Pushed: $IMAGE_NAME"
fi

echo ""
echo "Done."

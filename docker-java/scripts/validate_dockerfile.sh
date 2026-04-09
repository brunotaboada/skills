#!/usr/bin/env bash
# Validates a Dockerfile for Java application best practices.
# Usage: ./validate_dockerfile.sh /path/to/Dockerfile

set -euo pipefail

DOCKERFILE="${1:-Dockerfile}"
ERRORS=0
WARNINGS=0

info()  { echo "[INFO]  $*"; }
warn()  { echo "[WARN]  $*"; ((WARNINGS++)); }
error() { echo "[ERROR] $*"; ((ERRORS++)); }
pass()  { echo "[PASS]  $*"; }

echo "=== Dockerfile Validation for Java ==="
echo "File: $DOCKERFILE"
echo ""

if [[ ! -f "$DOCKERFILE" ]]; then
    error "Dockerfile not found: $DOCKERFILE"
    exit 1
fi

# 1. Multi-stage build check
STAGE_COUNT=$(grep -c '^FROM' "$DOCKERFILE" || true)
if [[ $STAGE_COUNT -ge 2 ]]; then
    pass "Multi-stage build detected ($STAGE_COUNT stages)"
else
    error "Single-stage build — must use multi-stage for production"
fi

# 2. Non-root user
if grep -q 'USER' "$DOCKERFILE" && ! grep -q 'USER root' "$DOCKERFILE"; then
    pass "Non-root USER directive found"
else
    error "No non-root USER found — container runs as root"
fi

# 3. HEALTHCHECK
if grep -q 'HEALTHCHECK' "$DOCKERFILE"; then
    pass "HEALTHCHECK instruction present"
else
    warn "No HEALTHCHECK instruction"
fi

# 4. EXPOSE
if grep -q 'EXPOSE' "$DOCKERFILE"; then
    pass "EXPOSE instruction present"
else
    warn "No EXPOSE instruction"
fi

# 5. No COPY of secrets
if grep -qi 'password\|secret\|token\|key' "$DOCKERFILE" | grep -qi 'COPY\|ADD'; then
    error "Potential secrets copied into image"
else
    pass "No obvious secrets in COPY/ADD instructions"
fi

# 6. Labels
if grep -q 'LABEL' "$DOCKERFILE"; then
    pass "OCI labels present"
else
    warn "No LABEL instructions — add OCI image labels"
fi

# 7. JVM container flags
if grep -q 'UseContainerSupport\|MaxRAMPercentage' "$DOCKERFILE"; then
    pass "JVM container-aware flags configured"
else
    warn "Missing JVM container flags (UseContainerSupport, MaxRAMPercentage)"
fi

# 8. .dockerignore check
DOCKERIGNORE_DIR=$(dirname "$DOCKERFILE")
if [[ -f "$DOCKERIGNORE_DIR/.dockerignore" ]]; then
    pass ".dockerignore file present"
else
    warn ".dockerignore not found — build context may include unnecessary files"
fi

echo ""
echo "=== Results ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
[[ $ERRORS -gt 0 ]] && echo "FAILED" && exit 1
echo "PASSED"
exit 0

#!/usr/bin/env bash
# Validates Kubernetes manifests for Java application best practices.
# Usage: ./validate_manifests.sh /path/to/k8s/

set -euo pipefail

MANIFEST_DIR="${1:-./k8s}"
ERRORS=0
WARNINGS=0

pass()  { echo "[PASS]  $*"; }
warn()  { echo "[WARN]  $*"; ((WARNINGS++)); }
error() { echo "[ERROR] $*"; ((ERRORS++)); }

echo "=== Kubernetes Manifest Validation ==="
echo "Directory: $MANIFEST_DIR"
echo ""

# Check required files
for file in deployment.yml service.yml configmap.yml; do
    if [[ -f "$MANIFEST_DIR/$file" ]]; then
        pass "$file present"
    else
        error "$file missing"
    fi
done

# Optional but recommended
for file in hpa.yml pdb.yml secret.yml; do
    if [[ -f "$MANIFEST_DIR/$file" ]]; then
        pass "$file present"
    else
        warn "$file missing (recommended for production)"
    fi
done

# Check deployment for required fields
if [[ -f "$MANIFEST_DIR/deployment.yml" ]]; then
    DEP="$MANIFEST_DIR/deployment.yml"

    # Resource limits
    if grep -q 'resources:' "$DEP" && grep -q 'limits:' "$DEP"; then
        pass "Resource limits defined"
    else
        error "Resource limits missing in deployment"
    fi

    # Probes
    if grep -q 'livenessProbe:' "$DEP"; then
        pass "Liveness probe configured"
    else
        error "Liveness probe missing"
    fi

    if grep -q 'readinessProbe:' "$DEP"; then
        pass "Readiness probe configured"
    else
        error "Readiness probe missing"
    fi

    if grep -q 'startupProbe:' "$DEP"; then
        pass "Startup probe configured (important for JVM)"
    else
        warn "Startup probe missing (recommended for JVM apps)"
    fi

    # Security context
    if grep -q 'runAsNonRoot: true' "$DEP"; then
        pass "runAsNonRoot enabled"
    else
        error "runAsNonRoot not set to true"
    fi

    if grep -q 'readOnlyRootFilesystem: true' "$DEP"; then
        pass "Read-only root filesystem"
    else
        warn "readOnlyRootFilesystem not enabled"
    fi

    # Labels
    if grep -q 'app.kubernetes.io/name' "$DEP"; then
        pass "Standard Kubernetes labels present"
    else
        warn "Missing standard app.kubernetes.io labels"
    fi
fi

# kubectl dry-run validation (if available)
if command -v kubectl &>/dev/null; then
    echo ""
    echo "--- kubectl dry-run ---"
    for f in "$MANIFEST_DIR"/*.yml; do
        if kubectl apply --dry-run=client -f "$f" 2>/dev/null; then
            pass "kubectl dry-run: $(basename "$f")"
        else
            warn "kubectl dry-run failed: $(basename "$f")"
        fi
    done
fi

echo ""
echo "=== Results ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
[[ $ERRORS -gt 0 ]] && echo "FAILED" && exit 1
echo "PASSED"
exit 0

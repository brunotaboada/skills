#!/usr/bin/env bash
# Validates a Spring Boot microservice project structure and configuration.
# Usage: ./validate_project.sh /path/to/project

set -euo pipefail

PROJECT_DIR="${1:-.}"
ERRORS=0
WARNINGS=0

info()  { echo "[INFO]  $*"; }
warn()  { echo "[WARN]  $*"; ((WARNINGS++)); }
error() { echo "[ERROR] $*"; ((ERRORS++)); }
pass()  { echo "[PASS]  $*"; }

echo "=== Spring Boot Microservice Validation ==="
echo "Project: $PROJECT_DIR"
echo ""

# 1. Check pom.xml exists
if [[ -f "$PROJECT_DIR/pom.xml" ]]; then
    pass "pom.xml found"
else
    error "pom.xml not found"
fi

# 2. Check required dependencies
if [[ -f "$PROJECT_DIR/pom.xml" ]]; then
    for dep in "spring-boot-starter-web" "spring-boot-starter-actuator" "spring-boot-starter-validation" "micrometer-registry-prometheus"; do
        if grep -q "$dep" "$PROJECT_DIR/pom.xml"; then
            pass "Dependency: $dep present"
        else
            warn "Dependency: $dep missing"
        fi
    done
fi

# 3. Check application.yml or application.properties
if [[ -f "$PROJECT_DIR/src/main/resources/application.yml" ]] || [[ -f "$PROJECT_DIR/src/main/resources/application.properties" ]]; then
    pass "Application configuration found"
    # Check for health probe config
    if grep -rq "probes" "$PROJECT_DIR/src/main/resources/"; then
        pass "Health probes configured"
    else
        warn "Health probes not configured"
    fi
    # Check graceful shutdown
    if grep -rq "graceful" "$PROJECT_DIR/src/main/resources/"; then
        pass "Graceful shutdown configured"
    else
        warn "Graceful shutdown not configured"
    fi
else
    error "No application configuration found"
fi

# 4. Check layered architecture
SRC_DIR=$(find "$PROJECT_DIR/src/main/java" -type d -name "controller" 2>/dev/null | head -1)
if [[ -n "$SRC_DIR" ]]; then
    pass "Controller layer found"
else
    warn "Controller layer missing"
fi

SVC_DIR=$(find "$PROJECT_DIR/src/main/java" -type d -name "service" 2>/dev/null | head -1)
if [[ -n "$SVC_DIR" ]]; then
    pass "Service layer found"
else
    warn "Service layer missing"
fi

# 5. Check for hardcoded values
if grep -rn "localhost:" "$PROJECT_DIR/src/main/resources/" 2>/dev/null | grep -v "#" | grep -qv "probes"; then
    warn "Hardcoded localhost found in config — externalize with env vars"
else
    pass "No hardcoded localhost in config"
fi

# 6. Check logback config
if [[ -f "$PROJECT_DIR/src/main/resources/logback-spring.xml" ]]; then
    pass "Logback configuration found"
else
    warn "logback-spring.xml not found — structured logging not configured"
fi

echo ""
echo "=== Results ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"

if [[ $ERRORS -gt 0 ]]; then
    echo "FAILED — fix errors before deployment"
    exit 1
else
    echo "PASSED"
    exit 0
fi

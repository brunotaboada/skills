#!/usr/bin/env bash
# Validates Spring Cloud configuration patterns.
# Usage: ./validate_cloud_setup.sh /path/to/project [patterns]
# Example: ./validate_cloud_setup.sh . config,eureka,circuitbreaker

set -euo pipefail

PROJECT_DIR="${1:-.}"
PATTERNS="${2:-config,eureka,circuitbreaker,gateway}"
ERRORS=0
WARNINGS=0

pass()  { echo "[PASS]  $*"; }
warn()  { echo "[WARN]  $*"; ((WARNINGS++)); }
error() { echo "[ERROR] $*"; ((ERRORS++)); }

echo "=== Spring Cloud Configuration Validation ==="
echo "Project: $PROJECT_DIR"
echo "Patterns: $PATTERNS"
echo ""

# Check Spring Cloud BOM
if grep -rq 'spring-cloud-dependencies' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
    pass "Spring Cloud BOM declared"
else
    error "Spring Cloud BOM (spring-cloud-dependencies) not found in pom.xml"
fi

# Pattern-specific checks
if [[ "$PATTERNS" == *"config"* ]]; then
    echo "--- Config Server ---"
    if grep -rq 'spring-cloud-starter-config' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
        pass "Config client dependency present"
    else
        error "spring-cloud-starter-config dependency missing"
    fi
    if grep -rq 'configserver\|config.import' "$PROJECT_DIR/src/main/resources/" 2>/dev/null; then
        pass "Config server connection configured"
    else
        warn "Config server connection not found in application config"
    fi
    if grep -rq 'fail-fast' "$PROJECT_DIR/src/main/resources/" 2>/dev/null; then
        pass "Config fail-fast enabled"
    else
        warn "Config fail-fast not configured (recommended for production)"
    fi
fi

if [[ "$PATTERNS" == *"eureka"* ]]; then
    echo "--- Eureka Discovery ---"
    if grep -rq 'spring-cloud-starter-netflix-eureka' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
        pass "Eureka client dependency present"
    else
        error "Eureka client dependency missing"
    fi
    if grep -rq 'eureka.client.service-url\|defaultZone' "$PROJECT_DIR/src/main/resources/" 2>/dev/null; then
        pass "Eureka server URL configured"
    else
        warn "Eureka server URL not found in config"
    fi
fi

if [[ "$PATTERNS" == *"circuitbreaker"* ]]; then
    echo "--- Circuit Breaker ---"
    if grep -rq 'circuitbreaker-resilience4j\|resilience4j' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
        pass "Resilience4j dependency present"
    else
        error "Resilience4j dependency missing"
    fi
    if grep -rq '@CircuitBreaker\|circuitbreaker:' "$PROJECT_DIR/src/" 2>/dev/null; then
        pass "Circuit breaker annotations or config found"
    else
        warn "No @CircuitBreaker annotations found in source"
    fi
    if grep -rq 'fallback' "$PROJECT_DIR/src/" 2>/dev/null; then
        pass "Fallback methods defined"
    else
        warn "No fallback methods found"
    fi
fi

if [[ "$PATTERNS" == *"gateway"* ]]; then
    echo "--- API Gateway ---"
    if grep -rq 'spring-cloud-starter-gateway' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
        pass "Gateway dependency present"
    else
        error "Gateway dependency missing"
    fi
    if grep -rq 'spring.cloud.gateway.routes\|gateway:' "$PROJECT_DIR/src/main/resources/" 2>/dev/null; then
        pass "Gateway routes configured"
    else
        warn "No gateway routes found in config"
    fi
fi

echo ""
echo "=== Results ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
[[ $ERRORS -gt 0 ]] && echo "FAILED" && exit 1
echo "PASSED"
exit 0

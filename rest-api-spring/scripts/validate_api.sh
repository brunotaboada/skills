#!/usr/bin/env bash
# Validates REST API project structure and patterns.
# Usage: ./validate_api.sh /path/to/project

set -euo pipefail

PROJECT_DIR="${1:-.}"
ERRORS=0
WARNINGS=0

pass()  { echo "[PASS]  $*"; }
warn()  { echo "[WARN]  $*"; ((WARNINGS++)); }
error() { echo "[ERROR] $*"; ((ERRORS++)); }

echo "=== REST API Validation ==="
echo "Project: $PROJECT_DIR"
echo ""

# 1. Check for springdoc dependency
if grep -rq 'springdoc-openapi' "$PROJECT_DIR/pom.xml" 2>/dev/null || \
   grep -rq 'springdoc-openapi' "$PROJECT_DIR/build.gradle" 2>/dev/null; then
    pass "SpringDoc OpenAPI dependency found"
else
    warn "SpringDoc OpenAPI dependency missing — no auto-generated API docs"
fi

# 2. Check for validation dependency
if grep -rq 'spring-boot-starter-validation' "$PROJECT_DIR/pom.xml" 2>/dev/null; then
    pass "Validation starter dependency found"
else
    warn "spring-boot-starter-validation missing"
fi

# 3. Check for global exception handler
if find "$PROJECT_DIR/src" -name '*ExceptionHandler*' -o -name '*ControllerAdvice*' 2>/dev/null | grep -q .; then
    pass "Global exception handler found"
else
    error "No global exception handler (@RestControllerAdvice)"
fi

# 4. Check for DTOs (should not expose entities directly)
if find "$PROJECT_DIR/src" -path '*/dto/*' 2>/dev/null | grep -q .; then
    pass "DTO pattern used (model/dto/ directory)"
else
    warn "No DTO directory found — may be exposing entities directly"
fi

# 5. Check for @Valid usage
if grep -rq '@Valid' "$PROJECT_DIR/src/main/java" 2>/dev/null; then
    pass "@Valid annotation used for input validation"
else
    warn "No @Valid annotations found in controllers"
fi

# 6. Check for OpenAPI annotations
if grep -rq '@Operation\|@Tag\|@ApiResponse' "$PROJECT_DIR/src/main/java" 2>/dev/null; then
    pass "OpenAPI annotations present"
else
    warn "No OpenAPI annotations found"
fi

# 7. Check for pagination
if grep -rq 'Pageable\|PageableDefault' "$PROJECT_DIR/src/main/java" 2>/dev/null; then
    pass "Pagination support detected"
else
    warn "No pagination support found"
fi

echo ""
echo "=== Results ==="
echo "Errors:   $ERRORS"
echo "Warnings: $WARNINGS"
[[ $ERRORS -gt 0 ]] && echo "FAILED" && exit 1
echo "PASSED"
exit 0

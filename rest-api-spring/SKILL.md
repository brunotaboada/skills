---
name: rest-api-spring
description: >
  Builds enterprise REST APIs with Spring Boot including input validation,
  global error handling with RFC 7807 Problem Details, OpenAPI/Swagger
  documentation, HATEOAS, API versioning, and pagination. Use when user
  asks to 'create a REST API', 'build a Spring Boot API', 'add OpenAPI
  docs to my Spring project', 'implement HATEOAS', 'add API versioning',
  or 'create CRUD endpoints with validation'.
metadata:
  author: cloud-native-java-team
  version: "1.0.0"
license: Apache-2.0
allowed-tools: Bash Read Edit
---

# Enterprise REST API with Spring Boot

## Overview

This skill generates production-quality REST APIs following enterprise
standards: proper HTTP semantics, input validation, consistent error
responses (RFC 7807), OpenAPI 3.1 documentation, HATEOAS links,
API versioning, pagination, and comprehensive testing.

## Workflow

1. **Define resources** — Identify entities, DTOs, and relationships
2. **Generate controller** — Use `scripts/generate_crud.py` for scaffolding
3. **Add validation** — Bean Validation on request DTOs
4. **Wire error handling** — Global exception handler with ProblemDetail
5. **Add OpenAPI docs** — Annotations and springdoc config
6. **Implement pagination** — Spring Data `Pageable` with HATEOAS links
7. **Add versioning** — URL path versioning (`/api/v1/...`)
8. **Test** — MockMvc integration tests
9. **Validate** — Run `scripts/validate_api.sh`

## Cloud Code Standards

### HTTP Method Semantics

| Method | Purpose | Idempotent | Response Code |
|---|---|---|---|
| GET | Retrieve resource(s) | Yes | 200 OK |
| POST | Create resource | No | 201 Created + Location header |
| PUT | Full update | Yes | 200 OK |
| PATCH | Partial update | No | 200 OK |
| DELETE | Remove resource | Yes | 204 No Content |

### Request/Response DTO Pattern

```java
// Request DTO with validation
public record CreateOrderRequest(
    @NotBlank(message = "Customer ID is required")
    String customerId,

    @NotEmpty(message = "At least one item is required")
    @Valid
    List<OrderItemRequest> items,

    @Size(max = 500, message = "Notes must be under 500 characters")
    String notes
) {}

// Response DTO
public record OrderResponse(
    String id,
    String customerId,
    List<OrderItemResponse> items,
    BigDecimal total,
    String status,
    Instant createdAt
) {}
```

Rules:
- Use Java records for DTOs (immutable)
- NEVER expose JPA entities directly in API responses
- Validate all input with Bean Validation annotations
- Use `@Valid` on nested objects

### Error Handling (RFC 7807)

```java
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(ResourceNotFoundException.class)
    public ProblemDetail handleNotFound(ResourceNotFoundException ex) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
            HttpStatus.NOT_FOUND, ex.getMessage());
        problem.setTitle("Resource Not Found");
        problem.setType(URI.create("https://api.example.com/errors/not-found"));
        problem.setProperty("timestamp", Instant.now());
        return problem;
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ProblemDetail handleValidation(MethodArgumentNotValidException ex) {
        ProblemDetail problem = ProblemDetail.forStatus(HttpStatus.BAD_REQUEST);
        problem.setTitle("Validation Error");
        Map<String, String> errors = ex.getBindingResult()
            .getFieldErrors().stream()
            .collect(Collectors.toMap(
                FieldError::getField,
                fe -> fe.getDefaultMessage() != null ? fe.getDefaultMessage() : "Invalid"
            ));
        problem.setProperty("errors", errors);
        return problem;
    }
}
```

### OpenAPI Documentation

```yaml
# application.yml
springdoc:
  api-docs:
    path: /api-docs
  swagger-ui:
    path: /swagger-ui.html
    tags-sorter: alpha
    operations-sorter: method
  default-produces-media-type: application/json
```

```java
@Tag(name = "Orders", description = "Order management API")
@RestController
@RequestMapping("/api/v1/orders")
public class OrderController {

    @Operation(summary = "Create an order")
    @ApiResponses({
        @ApiResponse(responseCode = "201", description = "Order created"),
        @ApiResponse(responseCode = "400", description = "Validation error")
    })
    @PostMapping
    public ResponseEntity<OrderResponse> create(
            @Valid @RequestBody CreateOrderRequest request) {
        // ...
    }
}
```

### Pagination

```java
@GetMapping
public ResponseEntity<PagedModel<EntityModel<OrderResponse>>> list(
        @ParameterObject Pageable pageable) {
    Page<OrderResponse> page = orderService.findAll(pageable);
    return ResponseEntity.ok(pagedAssembler.toModel(page));
}
```

Response includes: `_embedded`, `_links` (self, next, prev, first, last), `page` metadata.

### API Versioning

Preferred strategy: **URL path versioning**

```java
@RestController
@RequestMapping("/api/v1/orders")
public class OrderControllerV1 { ... }

@RestController
@RequestMapping("/api/v2/orders")
public class OrderControllerV2 { ... }
```

Rules:
- Support N-1 version minimum
- Version in URL path (not headers) for discoverability
- Document deprecation timeline in OpenAPI

## Quality Standards

- All endpoints documented with OpenAPI annotations
- All request DTOs validated with Bean Validation
- Consistent error format: RFC 7807 ProblemDetail
- Pagination on all collection endpoints
- Integration tests with MockMvc for every endpoint
- Response time < 200ms for simple CRUD operations

## File References

- API design standards: `references/api-design-standards.md`
- Error handling guide: `references/error-handling-patterns.md`
- Controller template: `assets/ControllerTemplate.java`
- Exception handler: `assets/GlobalExceptionHandler.java`
- OpenAPI config: `assets/openapi-config.yml`
- CRUD generator: `scripts/generate_crud.py`
- Validation script: `scripts/validate_api.sh`

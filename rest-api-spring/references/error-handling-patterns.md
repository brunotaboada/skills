# Error Handling Patterns for Spring Boot REST APIs

## RFC 7807 Problem Details

Spring Boot 3.x natively supports RFC 7807 via `ProblemDetail`.

### Standard Fields

| Field | Required | Description |
|---|---|---|
| `type` | Yes | URI identifying the error type |
| `title` | Yes | Short human-readable summary |
| `status` | Yes | HTTP status code |
| `detail` | No | Human-readable explanation |
| `instance` | No | URI identifying the specific occurrence |

### Custom Extensions

Add custom fields with `setProperty()`:

```java
problem.setProperty("timestamp", Instant.now());
problem.setProperty("traceId", MDC.get("traceId"));
problem.setProperty("errors", validationErrors);
```

### Example Response

```json
{
  "type": "https://api.example.com/errors/validation",
  "title": "Validation Error",
  "status": 400,
  "detail": "Request validation failed",
  "instance": "/api/v1/orders",
  "timestamp": "2024-01-15T10:30:00Z",
  "errors": {
    "customerId": "Customer ID is required",
    "items": "At least one item is required"
  }
}
```

## Exception Hierarchy

```
RuntimeException
├── ResourceNotFoundException      -> 404
├── DuplicateResourceException     -> 409
├── BusinessRuleViolationException  -> 422
└── ServiceUnavailableException     -> 503
```

Create a base `ApiException` class:

```java
public abstract class ApiException extends RuntimeException {
    private final HttpStatus status;
    private final String errorType;

    protected ApiException(String message, HttpStatus status, String errorType) {
        super(message);
        this.status = status;
        this.errorType = errorType;
    }

    public HttpStatus getStatus() { return status; }
    public String getErrorType() { return errorType; }
}
```

## Common Validation Annotations

| Annotation | Use |
|---|---|
| `@NotNull` | Field must not be null |
| `@NotBlank` | String must not be null/empty/blank |
| `@NotEmpty` | Collection must not be null/empty |
| `@Size(min, max)` | String/collection size bounds |
| `@Min` / `@Max` | Numeric bounds |
| `@Email` | Email format |
| `@Pattern` | Regex match |
| `@Valid` | Cascade validation to nested objects |
| `@Positive` | Number must be > 0 |

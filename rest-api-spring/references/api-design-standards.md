# REST API Design Standards

## Table of Contents
1. [URL Structure](#url-structure)
2. [HTTP Methods and Status Codes](#http-methods-and-status-codes)
3. [Request and Response Design](#request-and-response-design)
4. [Pagination](#pagination)
5. [Versioning](#versioning)
6. [Security](#security)

---

## URL Structure

### Conventions

- Use **nouns** for resources, not verbs: `/api/v1/orders` not `/api/v1/getOrders`
- Use **plural** names: `/orders` not `/order`
- Use **kebab-case** for multi-word: `/order-items` not `/orderItems`
- Nest for relationships: `/orders/{id}/items`
- Maximum 3 levels of nesting

### Examples

```
GET    /api/v1/orders              # List orders
GET    /api/v1/orders/{id}         # Get specific order
POST   /api/v1/orders              # Create order
PUT    /api/v1/orders/{id}         # Update order
DELETE /api/v1/orders/{id}         # Delete order
GET    /api/v1/orders/{id}/items   # List order items
```

---

## HTTP Methods and Status Codes

### Success Codes

| Status | When |
|---|---|
| 200 OK | GET, PUT, PATCH success |
| 201 Created | POST success (include Location header) |
| 204 No Content | DELETE success |

### Client Error Codes

| Status | When |
|---|---|
| 400 Bad Request | Validation failure, malformed request |
| 401 Unauthorized | Missing/invalid authentication |
| 403 Forbidden | Authenticated but not authorized |
| 404 Not Found | Resource does not exist |
| 409 Conflict | Duplicate resource, version conflict |
| 422 Unprocessable Entity | Semantically invalid request |

### Server Error Codes

| Status | When |
|---|---|
| 500 Internal Server Error | Unexpected server failure |
| 502 Bad Gateway | Upstream service failure |
| 503 Service Unavailable | Temporary overload |

---

## Request and Response Design

### Request DTOs

- Use Java records (immutable)
- Validate with Bean Validation annotations
- Separate Create and Update DTOs
- Never accept entity IDs in create requests (server generates them)

### Response DTOs

- Never expose JPA entities directly
- Include `id`, relevant fields, timestamps
- Use ISO 8601 for dates: `2024-01-15T10:30:00Z`
- Use consistent field naming (camelCase)

### Envelope vs Flat

Prefer **flat responses** for single resources:
```json
{
  "id": "abc-123",
  "name": "Widget",
  "createdAt": "2024-01-15T10:30:00Z"
}
```

Use **page wrapper** for collections (Spring Data Page format).

---

## Pagination

### Spring Data Page Pattern

Query parameters: `?page=0&size=20&sort=createdAt,desc`

Response:
```json
{
  "content": [...],
  "page": {
    "size": 20,
    "number": 0,
    "totalElements": 150,
    "totalPages": 8
  }
}
```

### Rules

- Default page size: 20
- Maximum page size: 100
- Always return total count and page metadata
- Support sorting with `sort` parameter

---

## Versioning

### URL Path Versioning (Recommended)

```
/api/v1/orders
/api/v2/orders
```

**Pros**: Explicit, cacheable, easy to route
**Cons**: URL changes between versions

### Deprecation Process

1. Announce deprecation with `Sunset` header and OpenAPI `deprecated` flag
2. Support N-1 version for minimum 6 months
3. Return `Warning` header on deprecated endpoints
4. Remove after sunset date

---

## Security

### API Security Checklist

- [ ] Authenticate all non-public endpoints
- [ ] Authorize at resource level (not just role-based)
- [ ] Validate all input (never trust client data)
- [ ] Rate limit by API key or user
- [ ] Use HTTPS only
- [ ] Set CORS to specific origins
- [ ] Return minimal error details in production
- [ ] Log all 4xx and 5xx responses
- [ ] Sanitize log output (no PII, no credentials)

# Sample REST API Output

Generated with:
```bash
python scripts/generate_crud.py --entity Order --package com.example.orderservice --id-type String
```

## Generated Files

```
src/main/java/com/example/orderservice/
├── controller/
│   └── OrderController.java      # REST endpoints with OpenAPI docs
├── service/
│   └── OrderService.java         # Business logic with transactions
├── repository/
│   └── OrderRepository.java      # Spring Data JPA repository
├── model/
│   ├── entity/
│   │   └── Order.java            # JPA entity with auditing
│   └── dto/
│       ├── CreateOrderRequest.java  # Validated create request
│       ├── UpdateOrderRequest.java  # Validated update request
│       └── OrderResponse.java       # Response DTO (record)
└── exception/
    └── ResourceNotFoundException.java
```

## Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/api/v1/orders?page=0&size=20` | List orders (paginated) |
| GET | `/api/v1/orders/{id}` | Get order by ID |
| POST | `/api/v1/orders` | Create order |
| PUT | `/api/v1/orders/{id}` | Update order |
| DELETE | `/api/v1/orders/{id}` | Delete order |

## Sample Requests

### Create Order
```bash
curl -X POST http://localhost:8080/api/v1/orders \
  -H 'Content-Type: application/json' \
  -d '{"name": "Widget Order #42"}'
# 201 Created
# Location: /api/v1/orders/abc-123
```

### Validation Error
```bash
curl -X POST http://localhost:8080/api/v1/orders \
  -H 'Content-Type: application/json' \
  -d '{"name": ""}'
# 400 Bad Request
# {
#   "type": "https://api.example.com/errors/validation",
#   "title": "Validation Error",
#   "status": 400,
#   "errors": {"name": "Name is required"}
# }
```

### OpenAPI Docs
```bash
# JSON schema
curl http://localhost:8080/api-docs

# Swagger UI
open http://localhost:8080/swagger-ui.html
```

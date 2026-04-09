# Sample Docker Output

This shows what the `docker-java` skill generates for a Spring Boot application.

## Generated Files

```
my-service/
├── Dockerfile              # Multi-stage optimized build
├── .dockerignore            # Excludes unnecessary files
├── docker-compose.yml       # Local dev with PostgreSQL
└── docker-compose.prod.yml  # Production overrides
```

## Build and Run

```bash
# Build image
docker build -t my-service:0.1.0 .

# Check image size
docker images my-service
# REPOSITORY   TAG    SIZE
# my-service   0.1.0  247MB

# Run container
docker run -d \
  --name my-service \
  -p 8080:8080 \
  -e DB_URL=jdbc:postgresql://db:5432/mydb \
  -e DB_USERNAME=prod \
  -e DB_PASSWORD=secret \
  --memory=512m \
  --cpus=1.0 \
  --read-only \
  --tmpfs /tmp \
  my-service:0.1.0

# Verify
curl http://localhost:8080/actuator/health
# {"status":"UP"}

# Scan for vulnerabilities
trivy image my-service:0.1.0
```

## Validation

```bash
bash scripts/validate_dockerfile.sh Dockerfile
# [PASS]  Multi-stage build detected (3 stages)
# [PASS]  Non-root USER directive found
# [PASS]  HEALTHCHECK instruction present
# [PASS]  JVM container-aware flags configured
# [PASS]  .dockerignore file present
# === Results ===
# Errors:   0
# Warnings: 0
# PASSED
```

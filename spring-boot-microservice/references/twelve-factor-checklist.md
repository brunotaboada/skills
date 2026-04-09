# 12-Factor App Checklist for Spring Boot

Use this checklist to verify a service meets 12-factor compliance.

## Checklist

- [ ] **I. Codebase** — One codebase in version control, many deploys
  - Single Git repository per microservice
  - No shared source code between services (use libraries/packages)

- [ ] **II. Dependencies** — Explicitly declare and isolate dependencies
  - All dependencies in `pom.xml` or `build.gradle`
  - No reliance on system-level packages
  - Use Maven wrapper (`mvnw`) for build tool version consistency

- [ ] **III. Config** — Store config in the environment
  - All environment-specific values via `${ENV_VAR:default}`
  - No config files per environment committed to repo
  - Use Spring profiles for structural differences only

- [ ] **IV. Backing services** — Treat backing services as attached resources
  - Database, cache, queue URLs injected via config
  - Service can swap backing services without code changes

- [ ] **V. Build, release, run** — Strictly separate build and run stages
  - `mvn clean package` produces immutable artifact
  - Same artifact promoted through dev -> staging -> prod
  - Configuration applied at release/run time, not build time

- [ ] **VI. Processes** — Execute the app as stateless processes
  - No sticky sessions; use Redis/external store for session data
  - No local file storage for user data

- [ ] **VII. Port binding** — Export services via port binding
  - Embedded server (Tomcat); no external WAR deployment
  - Port configurable via `${PORT:8080}`

- [ ] **VIII. Concurrency** — Scale out via the process model
  - Scale horizontally by running multiple instances
  - No in-process scheduling that requires singleton behavior

- [ ] **IX. Disposability** — Maximize robustness with fast startup and graceful shutdown
  - Startup < 10 seconds
  - Graceful shutdown enabled
  - Pre-stop hooks for Kubernetes

- [ ] **X. Dev/prod parity** — Keep dev, staging, and prod as similar as possible
  - Same Docker image across all environments
  - Use Testcontainers for local integration testing

- [ ] **XI. Logs** — Treat logs as event streams
  - Write to stdout/stderr only
  - Structured JSON format in production
  - No file-based logging appenders

- [ ] **XII. Admin processes** — Run admin/management tasks as one-off processes
  - Database migrations via Flyway/Liquibase
  - Admin tasks as separate containers or CLI commands

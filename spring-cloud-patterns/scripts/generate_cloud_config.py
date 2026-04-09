#!/usr/bin/env python3
"""Generate Spring Cloud configuration for a microservice.

Usage:
    python generate_cloud_config.py --name order-service --patterns config,eureka,circuitbreaker --output ./src/main/resources
"""
import argparse
import os
import textwrap


def parse_args():
    parser = argparse.ArgumentParser(description="Spring Cloud Config Generator")
    parser.add_argument("--name", required=True, help="Service name")
    parser.add_argument("--patterns", required=True,
                        help="Comma-separated patterns: config,eureka,circuitbreaker,gateway")
    parser.add_argument("--config-server", default="localhost:8888", help="Config server address")
    parser.add_argument("--eureka-server", default="localhost:8761", help="Eureka server address")
    parser.add_argument("--output", default="./src/main/resources", help="Output directory")
    return parser.parse_args()


def generate_config_client(args):
    return textwrap.dedent(f"""\
    # --- Spring Cloud Config Client ---
    spring:
      config:
        import: optional:configserver:http://${{{args.name.upper().replace('-','_')}_CONFIG_SERVER:{args.config_server}}}
      cloud:
        config:
          fail-fast: true
          retry:
            initial-interval: 1000
            max-attempts: 6
            max-interval: 5000
            multiplier: 1.5
    """)


def generate_eureka_client(args):
    return textwrap.dedent(f"""\
    # --- Eureka Service Discovery ---
    eureka:
      client:
        service-url:
          defaultZone: http://${{EUREKA_HOST:{args.eureka_server.split(':')[0]}}}:{args.eureka_server.split(':')[1]}/eureka/
        registry-fetch-interval-seconds: 15
      instance:
        prefer-ip-address: true
        lease-renewal-interval-in-seconds: 15
        lease-expiration-duration-in-seconds: 45
        instance-id: ${{spring.application.name}}:${{random.uuid}}
        metadata-map:
          version: ${{APP_VERSION:unknown}}
    """)


def generate_circuit_breaker(args):
    return textwrap.dedent(f"""\
    # --- Resilience4j Circuit Breaker ---
    resilience4j:
      circuitbreaker:
        configs:
          default:
            sliding-window-type: COUNT_BASED
            sliding-window-size: 10
            minimum-number-of-calls: 5
            failure-rate-threshold: 50
            wait-duration-in-open-state: 10s
            permitted-number-of-calls-in-half-open-state: 3
            automatic-transition-from-open-to-half-open-enabled: true
            record-exceptions:
              - java.io.IOException
              - java.net.SocketTimeoutException
              - org.springframework.web.client.HttpServerErrorException
      retry:
        configs:
          default:
            max-attempts: 3
            wait-duration: 1s
            exponential-backoff-multiplier: 2
            retry-exceptions:
              - java.io.IOException
              - java.net.SocketTimeoutException
      timelimiter:
        configs:
          default:
            timeout-duration: 5s
            cancel-running-future: true
    """)


def generate_gateway(args):
    return textwrap.dedent(f"""\
    # --- Spring Cloud Gateway ---
    spring:
      cloud:
        gateway:
          routes:
            - id: {args.name}
              uri: lb://{args.name}
              predicates:
                - Path=/api/v1/{args.name.replace('-service', '')}s/**
              filters:
                - StripPrefix=0
                - name: CircuitBreaker
                  args:
                    name: {args.name}-cb
                    fallbackUri: forward:/fallback/{args.name.replace('-service', '')}s
          default-filters:
            - name: Retry
              args:
                retries: 3
                statuses: BAD_GATEWAY,SERVICE_UNAVAILABLE
    """)


def main():
    args = parse_args()
    patterns = [p.strip() for p in args.patterns.split(",")]

    os.makedirs(args.output, exist_ok=True)

    print(f"Generating Spring Cloud config for: {args.name}")
    print(f"  Patterns: {', '.join(patterns)}")
    print(f"  Output: {args.output}")
    print()

    # Base config
    config = textwrap.dedent(f"""\
    spring:
      application:
        name: {args.name}

    server:
      port: ${{PORT:8080}}
      shutdown: graceful

    management:
      endpoints:
        web:
          exposure:
            include: health,info,prometheus,circuitbreakers
      endpoint:
        health:
          show-details: when_authorized
          probes:
            enabled: true

    """)

    generators = {
        "config": generate_config_client,
        "eureka": generate_eureka_client,
        "circuitbreaker": generate_circuit_breaker,
        "gateway": generate_gateway,
    }

    for pattern in patterns:
        if pattern in generators:
            config += "\n" + generators[pattern](args)
            print(f"  Added: {pattern}")
        else:
            print(f"  SKIP: Unknown pattern '{pattern}'")

    output_file = os.path.join(args.output, "application.yml")
    with open(output_file, "w") as f:
        f.write(config)
    print(f"\nGenerated: {output_file}")

    # Generate POM dependencies snippet
    deps_file = os.path.join(args.output, "cloud-dependencies.xml")
    deps = "<!-- Add these to your pom.xml dependencies -->\n"
    dep_map = {
        "config": "spring-cloud-starter-config",
        "eureka": "spring-cloud-starter-netflix-eureka-client",
        "circuitbreaker": "spring-cloud-starter-circuitbreaker-resilience4j",
        "gateway": "spring-cloud-starter-gateway",
    }
    for pattern in patterns:
        if pattern in dep_map:
            deps += textwrap.dedent(f"""\
            <dependency>
                <groupId>org.springframework.cloud</groupId>
                <artifactId>{dep_map[pattern]}</artifactId>
            </dependency>
            """)
    with open(deps_file, "w") as f:
        f.write(deps)
    print(f"Generated: {deps_file}")


if __name__ == "__main__":
    main()

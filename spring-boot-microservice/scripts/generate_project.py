#!/usr/bin/env python3
"""Generate a production-ready Spring Boot microservice scaffold.

Usage:
    python generate_project.py --name order-service --group com.example --java 21
"""
import argparse
import os
import shutil
import textwrap


def parse_args():
    parser = argparse.ArgumentParser(description="Spring Boot Microservice Generator")
    parser.add_argument("--name", required=True, help="Service name (e.g., order-service)")
    parser.add_argument("--group", default="com.example", help="Maven groupId")
    parser.add_argument("--java", default="21", choices=["17", "21"], help="Java version")
    parser.add_argument("--spring-boot", default="3.2.5", help="Spring Boot version")
    parser.add_argument("--output", default=".", help="Output directory")
    return parser.parse_args()


def to_package_path(group, name):
    artifact = name.replace("-", "")
    return os.path.join(*group.split("."), artifact)


def to_class_name(name):
    return "".join(word.capitalize() for word in name.split("-"))


def create_directory_structure(base, package_path):
    dirs = [
        f"src/main/java/{package_path}/config",
        f"src/main/java/{package_path}/controller",
        f"src/main/java/{package_path}/service",
        f"src/main/java/{package_path}/repository",
        f"src/main/java/{package_path}/model/entity",
        f"src/main/java/{package_path}/model/dto",
        f"src/main/java/{package_path}/exception",
        f"src/main/java/{package_path}/util",
        "src/main/resources",
        "src/test/java/" + package_path,
        "src/test/resources",
    ]
    for d in dirs:
        os.makedirs(os.path.join(base, d), exist_ok=True)


def write_pom(base, args):
    artifact = args.name
    pom = textwrap.dedent(f"""\
    <?xml version="1.0" encoding="UTF-8"?>
    <project xmlns="http://maven.apache.org/POM/4.0.0"
             xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
             xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
             https://maven.apache.org/xsd/maven-4.0.0.xsd">
        <modelVersion>4.0.0</modelVersion>
        <parent>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-parent</artifactId>
            <version>{args.spring_boot}</version>
            <relativePath/>
        </parent>
        <groupId>{args.group}</groupId>
        <artifactId>{artifact}</artifactId>
        <version>0.1.0-SNAPSHOT</version>
        <name>{artifact}</name>
        <description>Cloud-native microservice: {artifact}</description>
        <properties>
            <java.version>{args.java}</java.version>
        </properties>
        <dependencies>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-starter-web</artifactId>
            </dependency>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-starter-actuator</artifactId>
            </dependency>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-starter-validation</artifactId>
            </dependency>
            <dependency>
                <groupId>io.micrometer</groupId>
                <artifactId>micrometer-registry-prometheus</artifactId>
            </dependency>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-starter-test</artifactId>
                <scope>test</scope>
            </dependency>
        </dependencies>
        <build>
            <plugins>
                <plugin>
                    <groupId>org.springframework.boot</groupId>
                    <artifactId>spring-boot-maven-plugin</artifactId>
                    <configuration>
                        <layers>
                            <enabled>true</enabled>
                        </layers>
                    </configuration>
                </plugin>
            </plugins>
        </build>
        <profiles>
            <profile>
                <id>dev</id>
                <activation><activeByDefault>true</activeByDefault></activation>
            </profile>
            <profile>
                <id>staging</id>
            </profile>
            <profile>
                <id>prod</id>
            </profile>
        </profiles>
    </project>
    """)
    with open(os.path.join(base, "pom.xml"), "w") as f:
        f.write(pom)


def write_application_class(base, args, package_path):
    class_name = to_class_name(args.name)
    package = args.group + "." + args.name.replace("-", "")
    content = textwrap.dedent(f"""\
    package {package};

    import org.springframework.boot.SpringApplication;
    import org.springframework.boot.autoconfigure.SpringBootApplication;

    @SpringBootApplication
    public class {class_name}Application {{

        public static void main(String[] args) {{
            SpringApplication.run({class_name}Application.class, args);
        }}
    }}
    """)
    path = os.path.join(base, "src/main/java", package_path, f"{class_name}Application.java")
    with open(path, "w") as f:
        f.write(content)


def write_application_yml(base, args):
    content = textwrap.dedent(f"""\
    spring:
      application:
        name: {args.name}
      lifecycle:
        timeout-per-shutdown-phase: 30s

    server:
      port: ${{PORT:8080}}
      shutdown: graceful

    management:
      endpoints:
        web:
          exposure:
            include: health,info,prometheus,metrics
      endpoint:
        health:
          show-details: when_authorized
          probes:
            enabled: true
      health:
        livenessState:
          enabled: true
        readinessState:
          enabled: true

    logging:
      level:
        root: INFO
        {args.group}: DEBUG
    """)
    with open(os.path.join(base, "src/main/resources/application.yml"), "w") as f:
        f.write(content)


def write_logback_config(base):
    content = textwrap.dedent("""\
    <?xml version="1.0" encoding="UTF-8"?>
    <configuration>
        <include resource="org/springframework/boot/logging/logback/defaults.xml"/>

        <appender name="CONSOLE" class="ch.qos.logback.core.ConsoleAppender">
            <encoder class="net.logstash.logback.encoder.LogstashEncoder">
                <includeMdcKeyName>traceId</includeMdcKeyName>
                <includeMdcKeyName>spanId</includeMdcKeyName>
            </encoder>
        </appender>

        <appender name="CONSOLE_PLAIN" class="ch.qos.logback.core.ConsoleAppender">
            <encoder>
                <pattern>%d{ISO8601} [%thread] %-5level %logger{36} - %msg%n</pattern>
            </encoder>
        </appender>

        <springProfile name="dev">
            <root level="INFO">
                <appender-ref ref="CONSOLE_PLAIN"/>
            </root>
        </springProfile>

        <springProfile name="staging,prod">
            <root level="INFO">
                <appender-ref ref="CONSOLE"/>
            </root>
        </springProfile>
    </configuration>
    """)
    with open(os.path.join(base, "src/main/resources/logback-spring.xml"), "w") as f:
        f.write(content)


def write_global_exception_handler(base, args, package_path):
    package = args.group + "." + args.name.replace("-", "")
    content = textwrap.dedent(f"""\
    package {package}.exception;

    import org.springframework.http.HttpStatus;
    import org.springframework.http.ProblemDetail;
    import org.springframework.web.bind.annotation.ExceptionHandler;
    import org.springframework.web.bind.annotation.RestControllerAdvice;

    import java.time.Instant;

    @RestControllerAdvice
    public class GlobalExceptionHandler {{

        @ExceptionHandler(Exception.class)
        public ProblemDetail handleGenericException(Exception ex) {{
            ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.INTERNAL_SERVER_ERROR, ex.getMessage());
            problem.setTitle("Internal Server Error");
            problem.setProperty("timestamp", Instant.now());
            return problem;
        }}
    }}
    """)
    path = os.path.join(base, "src/main/java", package_path, "exception/GlobalExceptionHandler.java")
    with open(path, "w") as f:
        f.write(content)


def main():
    args = parse_args()
    base = os.path.join(args.output, args.name)
    package_path = to_package_path(args.group, args.name)

    print(f"Generating Spring Boot microservice: {args.name}")
    print(f"  Group: {args.group}")
    print(f"  Java: {args.java}")
    print(f"  Spring Boot: {args.spring_boot}")
    print(f"  Output: {base}")

    create_directory_structure(base, package_path)
    write_pom(base, args)
    write_application_class(base, args, package_path)
    write_application_yml(base, args)
    write_logback_config(base)
    write_global_exception_handler(base, args, package_path)

    print(f"\nProject '{args.name}' generated successfully at {base}")
    print("Next steps:")
    print(f"  cd {base}")
    print("  mvn spring-boot:run")
    print("  curl http://localhost:8080/actuator/health")


if __name__ == "__main__":
    main()

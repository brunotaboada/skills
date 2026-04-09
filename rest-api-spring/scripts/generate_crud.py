#!/usr/bin/env python3
"""Generate CRUD REST API scaffold for a given entity.

Usage:
    python generate_crud.py --entity Order --package com.example.orderservice --output ./src/main/java
"""
import argparse
import os
import textwrap


def parse_args():
    parser = argparse.ArgumentParser(description="CRUD API Generator for Spring Boot")
    parser.add_argument("--entity", required=True, help="Entity name in PascalCase (e.g., Order)")
    parser.add_argument("--package", required=True, help="Base Java package (e.g., com.example.orderservice)")
    parser.add_argument("--output", default="./src/main/java", help="Output base directory")
    parser.add_argument("--id-type", default="String", choices=["String", "Long", "UUID"], help="ID field type")
    return parser.parse_args()


def entity_lower(name):
    return name[0].lower() + name[1:]


def package_to_path(package):
    return os.path.join(*package.split("."))


def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    print(f"  CREATED: {path}")


def generate_entity(args, base_path):
    lower = entity_lower(args.entity)
    content = textwrap.dedent(f"""\
    package {args.package}.model.entity;

    import jakarta.persistence.*;
    import java.time.Instant;

    @Entity
    @Table(name = "{lower}s")
    public class {args.entity} {{

        @Id
        @GeneratedValue(strategy = GenerationType.UUID)
        private {args.id_type} id;

        @Column(nullable = false)
        private String name;

        @Column(nullable = false, updatable = false)
        private Instant createdAt;

        private Instant updatedAt;

        @PrePersist
        protected void onCreate() {{
            this.createdAt = Instant.now();
            this.updatedAt = Instant.now();
        }}

        @PreUpdate
        protected void onUpdate() {{
            this.updatedAt = Instant.now();
        }}

        // Getters and setters
        public {args.id_type} getId() {{ return id; }}
        public void setId({args.id_type} id) {{ this.id = id; }}
        public String getName() {{ return name; }}
        public void setName(String name) {{ this.name = name; }}
        public Instant getCreatedAt() {{ return createdAt; }}
        public Instant getUpdatedAt() {{ return updatedAt; }}
    }}
    """)
    write_file(os.path.join(base_path, "model/entity", f"{args.entity}.java"), content)


def generate_request_dto(args, base_path):
    content = textwrap.dedent(f"""\
    package {args.package}.model.dto;

    import jakarta.validation.constraints.NotBlank;
    import jakarta.validation.constraints.Size;

    public record Create{args.entity}Request(
        @NotBlank(message = "Name is required")
        @Size(min = 1, max = 255, message = "Name must be 1-255 characters")
        String name
    ) {{}}
    """)
    write_file(os.path.join(base_path, "model/dto", f"Create{args.entity}Request.java"), content)

    content2 = textwrap.dedent(f"""\
    package {args.package}.model.dto;

    import jakarta.validation.constraints.Size;

    public record Update{args.entity}Request(
        @Size(min = 1, max = 255, message = "Name must be 1-255 characters")
        String name
    ) {{}}
    """)
    write_file(os.path.join(base_path, "model/dto", f"Update{args.entity}Request.java"), content2)


def generate_response_dto(args, base_path):
    content = textwrap.dedent(f"""\
    package {args.package}.model.dto;

    import java.time.Instant;

    public record {args.entity}Response(
        {args.id_type} id,
        String name,
        Instant createdAt,
        Instant updatedAt
    ) {{}}
    """)
    write_file(os.path.join(base_path, "model/dto", f"{args.entity}Response.java"), content)


def generate_repository(args, base_path):
    content = textwrap.dedent(f"""\
    package {args.package}.repository;

    import {args.package}.model.entity.{args.entity};
    import org.springframework.data.jpa.repository.JpaRepository;
    import org.springframework.stereotype.Repository;

    @Repository
    public interface {args.entity}Repository extends JpaRepository<{args.entity}, {args.id_type}> {{
    }}
    """)
    write_file(os.path.join(base_path, "repository", f"{args.entity}Repository.java"), content)


def generate_service(args, base_path):
    lower = entity_lower(args.entity)
    content = textwrap.dedent(f"""\
    package {args.package}.service;

    import {args.package}.exception.ResourceNotFoundException;
    import {args.package}.model.dto.Create{args.entity}Request;
    import {args.package}.model.dto.Update{args.entity}Request;
    import {args.package}.model.dto.{args.entity}Response;
    import {args.package}.model.entity.{args.entity};
    import {args.package}.repository.{args.entity}Repository;

    import org.springframework.data.domain.Page;
    import org.springframework.data.domain.Pageable;
    import org.springframework.stereotype.Service;
    import org.springframework.transaction.annotation.Transactional;

    @Service
    @Transactional
    public class {args.entity}Service {{

        private final {args.entity}Repository repository;

        public {args.entity}Service({args.entity}Repository repository) {{
            this.repository = repository;
        }}

        @Transactional(readOnly = true)
        public Page<{args.entity}Response> findAll(Pageable pageable) {{
            return repository.findAll(pageable).map(this::toResponse);
        }}

        @Transactional(readOnly = true)
        public {args.entity}Response findById({args.id_type} id) {{
            return repository.findById(id)
                    .map(this::toResponse)
                    .orElseThrow(() -> new ResourceNotFoundException(
                            "{args.entity} not found with id: " + id));
        }}

        public {args.entity}Response create(Create{args.entity}Request request) {{
            {args.entity} entity = new {args.entity}();
            entity.setName(request.name());
            return toResponse(repository.save(entity));
        }}

        public {args.entity}Response update({args.id_type} id, Update{args.entity}Request request) {{
            {args.entity} entity = repository.findById(id)
                    .orElseThrow(() -> new ResourceNotFoundException(
                            "{args.entity} not found with id: " + id));
            if (request.name() != null) {{
                entity.setName(request.name());
            }}
            return toResponse(repository.save(entity));
        }}

        public void delete({args.id_type} id) {{
            if (!repository.existsById(id)) {{
                throw new ResourceNotFoundException("{args.entity} not found with id: " + id);
            }}
            repository.deleteById(id);
        }}

        private {args.entity}Response toResponse({args.entity} entity) {{
            return new {args.entity}Response(
                    entity.getId(),
                    entity.getName(),
                    entity.getCreatedAt(),
                    entity.getUpdatedAt()
            );
        }}
    }}
    """)
    write_file(os.path.join(base_path, "service", f"{args.entity}Service.java"), content)


def generate_controller(args, base_path):
    lower = entity_lower(args.entity)
    content = textwrap.dedent(f"""\
    package {args.package}.controller;

    import {args.package}.model.dto.Create{args.entity}Request;
    import {args.package}.model.dto.Update{args.entity}Request;
    import {args.package}.model.dto.{args.entity}Response;
    import {args.package}.service.{args.entity}Service;

    import io.swagger.v3.oas.annotations.Operation;
    import io.swagger.v3.oas.annotations.responses.ApiResponse;
    import io.swagger.v3.oas.annotations.responses.ApiResponses;
    import io.swagger.v3.oas.annotations.tags.Tag;
    import jakarta.validation.Valid;
    import org.springframework.data.domain.Page;
    import org.springframework.data.domain.Pageable;
    import org.springframework.data.web.PageableDefault;
    import org.springframework.http.ResponseEntity;
    import org.springframework.web.bind.annotation.*;
    import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

    import java.net.URI;

    @Tag(name = "{args.entity}s", description = "{args.entity} management API")
    @RestController
    @RequestMapping("/api/v1/{lower}s")
    public class {args.entity}Controller {{

        private final {args.entity}Service service;

        public {args.entity}Controller({args.entity}Service service) {{
            this.service = service;
        }}

        @Operation(summary = "List all {lower}s with pagination")
        @GetMapping
        public ResponseEntity<Page<{args.entity}Response>> list(
                @PageableDefault(size = 20) Pageable pageable) {{
            return ResponseEntity.ok(service.findAll(pageable));
        }}

        @Operation(summary = "Get {lower} by ID")
        @ApiResponses({{
            @ApiResponse(responseCode = "200", description = "{args.entity} found"),
            @ApiResponse(responseCode = "404", description = "{args.entity} not found")
        }})
        @GetMapping("/{{id}}")
        public ResponseEntity<{args.entity}Response> getById(@PathVariable {args.id_type} id) {{
            return ResponseEntity.ok(service.findById(id));
        }}

        @Operation(summary = "Create a new {lower}")
        @ApiResponses({{
            @ApiResponse(responseCode = "201", description = "{args.entity} created"),
            @ApiResponse(responseCode = "400", description = "Validation error")
        }})
        @PostMapping
        public ResponseEntity<{args.entity}Response> create(
                @Valid @RequestBody Create{args.entity}Request request) {{
            {args.entity}Response created = service.create(request);
            URI location = ServletUriComponentsBuilder.fromCurrentRequest()
                    .path("/{{id}}").buildAndExpand(created.id()).toUri();
            return ResponseEntity.created(location).body(created);
        }}

        @Operation(summary = "Update an existing {lower}")
        @PutMapping("/{{id}}")
        public ResponseEntity<{args.entity}Response> update(
                @PathVariable {args.id_type} id,
                @Valid @RequestBody Update{args.entity}Request request) {{
            return ResponseEntity.ok(service.update(id, request));
        }}

        @Operation(summary = "Delete a {lower}")
        @ApiResponse(responseCode = "204", description = "{args.entity} deleted")
        @DeleteMapping("/{{id}}")
        public ResponseEntity<Void> delete(@PathVariable {args.id_type} id) {{
            service.delete(id);
            return ResponseEntity.noContent().build();
        }}
    }}
    """)
    write_file(os.path.join(base_path, "controller", f"{args.entity}Controller.java"), content)


def generate_exception(args, base_path):
    content = textwrap.dedent(f"""\
    package {args.package}.exception;

    public class ResourceNotFoundException extends RuntimeException {{
        public ResourceNotFoundException(String message) {{
            super(message);
        }}
    }}
    """)
    write_file(os.path.join(base_path, "exception", "ResourceNotFoundException.java"), content)


def main():
    args = parse_args()
    base_path = os.path.join(args.output, package_to_path(args.package))

    print(f"Generating CRUD API for: {args.entity}")
    print(f"  Package: {args.package}")
    print(f"  ID type: {args.id_type}")
    print(f"  Output: {base_path}")
    print()

    generate_entity(args, base_path)
    generate_request_dto(args, base_path)
    generate_response_dto(args, base_path)
    generate_repository(args, base_path)
    generate_service(args, base_path)
    generate_controller(args, base_path)
    generate_exception(args, base_path)

    print(f"\nCRUD API for '{args.entity}' generated successfully.")
    print(f"Endpoints:")
    lower = entity_lower(args.entity)
    print(f"  GET    /api/v1/{lower}s       - List with pagination")
    print(f"  GET    /api/v1/{lower}s/{{id}}  - Get by ID")
    print(f"  POST   /api/v1/{lower}s       - Create")
    print(f"  PUT    /api/v1/{lower}s/{{id}}  - Update")
    print(f"  DELETE /api/v1/{lower}s/{{id}}  - Delete")


if __name__ == "__main__":
    main()

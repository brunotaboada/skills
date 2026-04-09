package {{PACKAGE}}.controller;

import {{PACKAGE}}.model.dto.Create{{Entity}}Request;
import {{PACKAGE}}.model.dto.Update{{Entity}}Request;
import {{PACKAGE}}.model.dto.{{Entity}}Response;
import {{PACKAGE}}.service.{{Entity}}Service;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.responses.ApiResponses;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springdoc.core.annotations.ParameterObject;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

import java.net.URI;

@Tag(name = "{{Entity}}s", description = "{{Entity}} management API")
@RestController
@RequestMapping("/api/v1/{{entity}}s")
public class {{Entity}}Controller {

    private final {{Entity}}Service service;

    public {{Entity}}Controller({{Entity}}Service service) {
        this.service = service;
    }

    @Operation(summary = "List all {{entity}}s with pagination")
    @GetMapping
    public ResponseEntity<Page<{{Entity}}Response>> list(
            @ParameterObject @PageableDefault(size = 20) Pageable pageable) {
        return ResponseEntity.ok(service.findAll(pageable));
    }

    @Operation(summary = "Get {{entity}} by ID")
    @ApiResponses({
        @ApiResponse(responseCode = "200", description = "{{Entity}} found"),
        @ApiResponse(responseCode = "404", description = "{{Entity}} not found")
    })
    @GetMapping("/{id}")
    public ResponseEntity<{{Entity}}Response> getById(
            @Parameter(description = "{{Entity}} ID") @PathVariable String id) {
        return ResponseEntity.ok(service.findById(id));
    }

    @Operation(summary = "Create a new {{entity}}")
    @ApiResponses({
        @ApiResponse(responseCode = "201", description = "{{Entity}} created"),
        @ApiResponse(responseCode = "400", description = "Validation error")
    })
    @PostMapping
    public ResponseEntity<{{Entity}}Response> create(
            @Valid @RequestBody Create{{Entity}}Request request) {
        {{Entity}}Response created = service.create(request);
        URI location = ServletUriComponentsBuilder.fromCurrentRequest()
                .path("/{id}").buildAndExpand(created.id()).toUri();
        return ResponseEntity.created(location).body(created);
    }

    @Operation(summary = "Update an existing {{entity}}")
    @ApiResponses({
        @ApiResponse(responseCode = "200", description = "{{Entity}} updated"),
        @ApiResponse(responseCode = "404", description = "{{Entity}} not found"),
        @ApiResponse(responseCode = "400", description = "Validation error")
    })
    @PutMapping("/{id}")
    public ResponseEntity<{{Entity}}Response> update(
            @PathVariable String id,
            @Valid @RequestBody Update{{Entity}}Request request) {
        return ResponseEntity.ok(service.update(id, request));
    }

    @Operation(summary = "Delete a {{entity}}")
    @ApiResponse(responseCode = "204", description = "{{Entity}} deleted")
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable String id) {
        service.delete(id);
        return ResponseEntity.noContent().build();
    }
}

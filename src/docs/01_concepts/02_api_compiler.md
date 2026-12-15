# API Compiler

## Overview

The seedGen API Compiler is responsible for discovering, interpreting, validating, and loading an API application's endpoint structure.

It transforms the application's filesystem organization into a semantic API catalog, validates the endpoint definitions, loads the endpoints that satisfy the structural requirements, and produces a `SeedGenCompiledAPI` instance.

The resulting object represents the compiled API and can be mounted directly onto a FastAPI application.

The compiler is not simply a mechanism for discovering routers. It provides a structured compilation process that separates filesystem interpretation, structural validation, endpoint loading, and FastAPI integration.

## Compilation Pipeline

The compilation process is organized into the following stages:

```text
application_root
       │
       ▼
SeedGenCatalogBuilder
       │
       ▼
ApiCatalog
       │
       ▼
SeedGenCatalogValidator
       │
       ▼
Grammar Diagnostics
       │
       ▼
SeedGenRouterLoader
       │
       ├── Compiled Routers
       └── Load Errors
       │
       ▼
SeedGenCompiledAPI
       │
       ▼
compiled_api.mount(api)
       │
       ▼
FastAPI Application
```

Each stage has a clearly defined responsibility:

| Component | Responsibility |
|---|---|
| `SeedGenCatalogBuilder` | Discovers and interprets the filesystem structure, producing an API catalog. |
| `SeedGenCatalogValidator` | Validates the catalog against the seedGen endpoint grammar. |
| `SeedGenRouterLoader` | Imports and loads endpoints that pass structural validation. |
| `SeedGenCompiledAPI` | Represents the result of the compilation process. |
| `SeedGenAPICompiler` | Coordinates the compilation pipeline and presents its result. |

This separation allows the compiler to distinguish structural problems from errors that occur while loading endpoint implementations.

## Compilation Entry Point

Compilation starts with `SeedGenAPICompiler.compile()`.

The developer provides the filesystem location that defines the scope of the API application:

```python
from pathlib import Path

from seedgen_core import SeedGenAPICompiler

compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules"),
)
```

The result is a `SeedGenCompiledAPI` instance containing the information produced during compilation.

The compiled API can then be mounted onto a FastAPI application:

```python
compiled_api.mount(api)
```

This integrates the successfully loaded routers into the FastAPI application, preserving their associated module prefixes.

## Application Root

`application_root` defines the filesystem boundary that the compiler interprets as an API application.

The compiler does not assume a fixed directory name or require the root to be a folder named `modules`.

Any valid application root can be supplied:

```python
compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules/test_endpoint"),
)
```

The root is normalized using:

```python
application_root = application_root.resolve()
```

This ensures that filesystem discovery and path construction operate against a consistent absolute location.

All endpoint discovery and structural interpretation take place within this compilation boundary.

## Compilation Context

The compiler uses `SeedGenCompilationContext` to expose the current `application_root` during compilation.

This context is implemented using a dedicated `ContextVar` and is independent of the `ExecutionContext` used during endpoint execution.

The distinction is intentional:

- **Compilation Context** belongs to the API compilation process.
- **Execution Context** belongs to the execution of an individual endpoint.

The compiler establishes the compilation context before starting the pipeline and restores the previous context using the corresponding context token when compilation finishes.

This prevents compilation-specific information from becoming part of the endpoint execution lifecycle.

## API Catalog

The API catalog is the semantic representation of the application structure discovered by the compiler.

`SeedGenCatalogBuilder` creates this representation by interpreting the filesystem organization according to the seedGen endpoint grammar.

The builder performs the following operations:

1. Discovers `endpoint.py` files within `application_root`.
2. Determines the HTTP method from the directory immediately containing each endpoint.
3. Determines the module from the first directory level below `application_root`.
4. Constructs the corresponding Python import path.
5. Interprets endpoint routing information through `EndpointRoute.from_file()`.
6. Creates the corresponding `ApiEndpoint` entries.
7. Loads module metadata.

The resulting `ApiCatalog` provides the structural information required by subsequent validation and loading stages.

### Module and Endpoint Routes

seedGen distinguishes between the module prefix and the endpoint route.

For example, consider the following structure:

```text
modules/
└── usuarios/
    └── get/
        └── endpoint.py
```

The resulting routing information is:

| Property | Value |
|---|---|
| Module | `usuarios` |
| Module route | `/usuarios` |
| Endpoint route | `/` |

The final public route is obtained by combining the module prefix and endpoint route:

```text
/usuarios
```

The endpoint route is relative to its module. It is not interpreted as a globally unique route.

This distinction is also used during endpoint validation.

## Grammar Validation

Before importing endpoint implementations, the compiler validates the catalog against the seedGen endpoint grammar.

`SeedGenCatalogValidator` currently checks:

- Valid HTTP methods.
- Route parameter syntax using the `_param_` convention.
- Logical endpoint duplication.

The logical identity of an endpoint is defined by:

```python
(
    endpoint.module,
    endpoint.method,
    endpoint.route,
)
```

Because endpoint routes are relative to their modules, the module is part of the endpoint identity.

This validation ensures that structurally invalid endpoints are rejected before the compiler attempts to load them.

### Grammar Diagnostics

Structural validation results are represented by `GrammarDiagnostic`.

An endpoint with a grammar diagnostic is not loaded.

For example:

```text
[REJECT]
```

A rejected endpoint has a structural problem that prevents it from participating in the compilation process.

Grammar diagnostics are kept separate from endpoint loading errors.

## Endpoint Loading

After validation, `SeedGenRouterLoader` attempts to import and load each structurally valid endpoint independently.

A loading failure does not abort the entire compilation process.

Instead, the loader records the failure in `load_errors` and continues processing the remaining endpoints.

This behavior allows the compiler to produce a partial compilation result when some endpoints cannot be loaded.

### Load Errors

A load error is represented by `SeedGenLoadError`.

Unlike a grammar diagnostic, a load error does not indicate that the endpoint violates the seedGen grammar.

It indicates that the endpoint could not be imported or loaded in the current execution environment.

For example:

```text
ModuleNotFoundError: No module named 'sqlalchemy'
```

This may occur when an endpoint imports an application dependency that is not installed in the environment.

The distinction is fundamental:

| Result | Meaning | Compiler behavior |
|---|---|---|
| Grammar Diagnostic | The endpoint violates the structural grammar. | Rejects the endpoint. |
| Load Error | The endpoint is structurally valid but could not be loaded. | Records the error and continues. |

This separation prevents environmental or application-specific dependency problems from being incorrectly classified as errors in the seedGen endpoint grammar.

## Compiled Routers

The compiler preserves the semantic relationship between each loaded router and its module prefix through `SeedGenCompiledRouter`.

```python
@dataclass(slots=True)
class SeedGenCompiledRouter:
    router: APIRouter
    prefix: str
```

The compiled router contains:

- The FastAPI `APIRouter` instance.
- The module prefix associated with that router.

This representation allows the compiled API to mount routers directly:

```python
api.include_router(
    compiled_router.router,
    prefix=compiled_router.prefix,
)
```

Preserving the prefix as part of the compiled router avoids reconstructing routing information during integration.

It also keeps the compiler independent of unnecessary manipulation of FastAPI's internal route structures.

### Root Endpoint Routes

The seedGen endpoint grammar uses `/` to represent an endpoint located directly at the root of a module.

During router composition, this route is normalized internally so that the module prefix and endpoint route produce the expected public route.

The endpoint grammar remains unchanged. Route normalization belongs to router composition.

## Compiled API

`SeedGenCompiledAPI` represents the final result of the compilation process.

It retains the information required to inspect and integrate the compiled API:

| Property | Description |
|---|---|
| `application_root` | Normalized filesystem root used for compilation. |
| `routers` | Successfully loaded compiled routers. |
| `catalog` | Semantic API catalog produced during discovery. |
| `diagnostics` | Structural validation results. |
| `load_errors` | Errors encountered while loading endpoints. |

The compiled API can be inspected before being mounted onto FastAPI.

For example:

```python
compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules"),
)

compiled_api.mount(api)
```

This separates the compilation result from the FastAPI application that will consume it.

The compiler can therefore provide a structured representation of the API independently of the mounting operation.

## Catalog Rendering

seedGen provides `ApiCatalogJsonRenderer` to represent the compilation catalog as JSON.

This representation makes the compiler output inspectable independently of FastAPI's runtime routing structures.

The rendered information includes:

- Application root.
- Discovered endpoints.
- Module names.
- HTTP methods.
- Endpoint routes.
- Route parameters.
- Filesystem paths.
- Loaded routers.
- Effective routes.
- Grammar diagnostics.

This provides a useful way to examine how the compiler interpreted the application structure and to inspect its validation results.

## Compilation and Application Integration

The API Compiler establishes a clear boundary between application organization and API integration.

The complete process can be summarized as:

```text
Filesystem
    │
    ▼
SeedGen Endpoint Grammar
    │
    ▼
Semantic API Catalog
    │
    ▼
Structural Validation
    │
    ▼
Endpoint Loading
    │
    ▼
Compiled API
    │
    ▼
FastAPI Integration
```

The developer organizes the application according to the seedGen structure and provides its implementation.

The compiler interprets that structure, validates it, loads the available endpoints, and produces the compiled API.

FastAPI remains the underlying web framework and runtime integration layer.

## Summary

The seedGen API Compiler transforms an application's filesystem structure into a validated and inspectable API representation.

Its responsibilities are deliberately separated into discovery, catalog construction, grammar validation, endpoint loading, and FastAPI integration.

By distinguishing structural diagnostics from loading errors, preserving module routing information, and exposing a semantic compilation result, the compiler provides a consistent foundation for building modular API applications with seedGen.
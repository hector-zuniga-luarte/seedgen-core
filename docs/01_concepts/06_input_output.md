# Input and Output

## Overview

seedGen Core establishes a standardized approach to endpoint input and output.

The purpose is to provide a consistent contract between API endpoints and their consumers, while allowing each application to define its own input schemas and response data.

The input is optional. An endpoint may receive data from the client, but it is not required to do so.

The output, however, is always structured through `SeedGenResponse`.

This distinction allows endpoints to support different operation types without compromising the consistency of the API response contract.

## Input

### Request Input Is Optional

An endpoint does not necessarily need to receive input data from the client.

For example, an endpoint that retrieves information using the authenticated user's identity may not require a request body. An endpoint that creates or updates a resource will normally require one.

The API application defines the input schema according to the operation being implemented.

Typical input mechanisms include:

- Request body.
- Query parameters.
- Path parameters.
- Other parameters supported by FastAPI.

When an endpoint requires a request body, the application should define an appropriate Pydantic schema and declare it in the endpoint signature.

Example:

```python
from pydantic import BaseModel


class UserInput(BaseModel):
    name: str
    email: str


@seedgen()
async def endpoint(
    request: Request,
    data: UserInput,
) -> SeedGenResponse:
    ...
```

For an endpoint that does not require a request body:

```python
@seedgen()
async def endpoint(request: Request) -> SeedGenResponse:
    ...
```

Both endpoints follow the same seedGen execution contract.

### The FastAPI Request Object

The optional nature of endpoint input must not be confused with the FastAPI `Request` object.

Every endpoint managed by `@seedgen()` must explicitly declare `request: Request` as a function parameter.

This requirement is independent of whether the endpoint receives a request body or other input data.

The `Request` object provides seedGen with access to the current HTTP request and its associated execution context, including `request.state` and application state.

For additional details, see [Decorators](04_decorators.md) and [IVPPR Processing](05_ivppr.md).

## Output

### SeedGenResponse Is Mandatory

Every endpoint managed by seedGen must return a `SeedGenResponse` instance.

This is a fundamental part of the framework's endpoint contract.

The response must not be returned as an arbitrary dictionary, a plain Pydantic model, or an unstructured value.

Instead, the application constructs a `SeedGenResponse` containing the data appropriate for the operation.

Example:

```python
async def respond(result: ProcessResult) -> SeedGenResponse:
    return SeedGenResponse(
        data={
            "id": 125,
            "name": "John Smith",
            "email": "john.smith@example.com",
        },
    )
```

The endpoint returns the response produced by the IVPPR execution:

```python
return await seedgen_execute(
    init=init,
    validate=validate,
    process=process,
    persist=persist,
    respond=respond,
)
```

### Why Is the Response Standardized?

A standardized response provides a common contract across the entire API application.

Regardless of the endpoint or business operation, consumers can rely on a consistent response structure.

This provides several benefits:

- **Consistency:** all endpoints follow the same response contract.
- **Predictability:** clients can process responses without implementing endpoint-specific handling for the response envelope.
- **Controlled exposure:** the framework can apply its response filtering mechanisms before returning information to the client.
- **Error integration:** successful and failed executions follow a common response model.
- **Observability:** response information can be associated with the endpoint execution context.
- **Maintainability:** changes to the common response contract can be managed centrally.

The application remains responsible for the meaning and structure of its business data. seedGen provides the standardized response envelope.

### Successful Response Example

A successful endpoint response follows the `SeedGenResponse` structure.

For example:

```json
{
    "http_status_code": 200,
    "http_status_description": "HTTP_200_OK",
    "data": {
        "id": 125,
        "name": "John Smith",
        "email": "john.smith@example.com"
    }
}
```

The `data` property contains the application-level information returned by the endpoint.

Its internal structure depends on the operation and is defined by the API application.

An endpoint may return a collection, an individual resource, an operation result, or another appropriate data structure.

The response envelope remains consistent.

## Standard Error Responses

Errors are also part of the standardized output contract.

seedGen manages endpoint execution errors through its error-handling mechanisms, producing structured error information rather than exposing arbitrary exception details directly to the client.

The error response distinguishes between information intended for public consumption and diagnostic information intended for troubleshooting.

### Public Error Information

The `error_public_information` object contains the information that can be exposed to the API consumer.

Example:

```json
{
    "error_public_information": {
        "http_status_code": 400,
        "http_status_description": "HTTP_400_BAD_REQUEST",
        "error_id": "c7a75bd1-cefd-4cf3-b1cb-8ad591ef446a",
        "error_type": "LOGICAL",
        "message": "Authentication failed."
    }
}
```

Its fields provide the following information:

| Field | Description |
|---|---|
| `http_status_code` | HTTP status code associated with the error. |
| `http_status_description` | Standardized HTTP status description. |
| `error_id` | Unique identifier associated with the error occurrence. |
| `error_type` | Classification of the error. |
| `message` | Public description of the error. |

The public message must provide useful information without exposing internal implementation details or sensitive data.

### Debug Information

When diagnostic information is available and permitted by the execution configuration, the response may also include `error_debug_information`.

This section is intended to support troubleshooting and development.

It may contain technical details associated with the error, such as exception information and diagnostic context.

Its content is subject to the framework's sensitive-data filtering mechanisms.

Diagnostic information must not be treated as public application data.

The exposure of diagnostic information is controlled by the execution trace configuration. It should not be assumed to be present in every error response.

### Execution Context

The error response may also include `execution_context`.

This section associates the error with the execution in which it occurred.

It provides contextual information useful for identifying and analyzing the failed operation.

The execution context is part of seedGen's observability model and is separate from the public error description.

### Error Response Structure

A structured error response follows this general organization:

```json
{
    "error_public_information": {
        "http_status_code": 400,
        "http_status_description": "HTTP_400_BAD_REQUEST",
        "error_id": "c7a75bd1-cefd-4cf3-b1cb-8ad591ef446a",
        "error_type": "LOGICAL",
        "message": "Authentication failed."
    },
    "error_debug_information": {},
    "execution_context": {}
}
```

The example illustrates the response organization. The presence and contents of diagnostic information depend on the execution configuration and the information available for the error.

## Error Classification

seedGen distinguishes errors according to their nature.

The `error_type` field identifies the error classification.

For example:

- **LOGICAL:** an error resulting from an application or business condition that prevents the requested operation.
- **TECHNICAL:** an error resulting from a technical failure during execution.

The HTTP status code and public message provide the corresponding information to the API consumer.

The application can raise controlled seedGen errors when an operation cannot continue, while the execution manager handles exceptions raised during endpoint execution.

This allows expected application failures and unexpected technical failures to follow the framework's standardized error-handling process.

## Design Principles

The input and output model follows a small set of principles:

**Flexible input**

An endpoint receives only the input required by its operation. A request body is not mandatory when the operation does not need one.

**Mandatory execution request**

The FastAPI `Request` parameter remains mandatory for every endpoint managed by seedGen, regardless of the endpoint's input requirements.

**Mandatory structured output**

Every endpoint returns a `SeedGenResponse`. This ensures that the API application maintains a consistent response contract.

**Separation of business data and response envelope**

The API application defines the business data. seedGen provides the common response structure and execution-related handling.

**Controlled error exposure**

Public error information is separated from diagnostic information, allowing the framework to support observability without unnecessarily exposing internal details.

## Conclusion

seedGen separates the flexibility of endpoint input from the consistency of endpoint output.

An endpoint may receive input when its operation requires it, but every endpoint must explicitly declare the FastAPI `Request` object and return a structured `SeedGenResponse`.

This establishes a predictable contract for API consumers while preserving the application's freedom to define its own business data and processing logic.

## Real error log example

```json
{
  "error_public_information": {
    "http_status_code": 400,
    "http_status_description": "HTTP_400_BAD_REQUEST",
    "error_id": "2ec39c0e-10bc-4084-b684-657be806db01",
    "error_type": "LOGICAL",
    "message": "El PIN de recuperación es inválido."
  },
  "error_debug_information": {
    "debug_message": "El PIN de recuperación ha expirado.",
    "debug_detail": null,
    "file": "endpoint.py",
    "line": 109,
    "full_file_path": "C:/software/projects/seedgen/seedgen-api/app/modules/auth/validate_recovery_pin/post/endpoint.py",
    "exception_stack": null
  },
  "execution_context": {
    "endpoint_context": {
      "identity": null,
      "client": null,
      "shared": null,
      "trace": false
    },
    "request_context": {
      "method": "POST",
      "path": "/auth/validate-recovery-pin",
      "url": "http://localhost:8000/auth/validate-recovery-pin",
      "query_params": {},
      "path_params": {},
      "body": {
        "email": "hector.zuniga.luarte@gmail.com",
        "pin": "611807"
      }
    },
    "technical_context": {
      "timestamp": {
        "local_formatted": "19.11.2026 23:04:49",
        "local": "2026-11-19T23:04:49.621129-03:00",
        "timezone": "America/Santiago",
        "utc": "2026-11-20T02:04:49.621129+00:00",
        "offset": -10800
      },
      "elapsed_time": {
        "value": 26.147999999921012,
        "unit": "ms"
      },
      "http": {
        "client_ip": "127.0.0.1",
        "forwarded_for": null,
        "host": "localhost:8000",
        "scheme": "http",
        "http_version": "1.1",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36",
        "referer": "http://localhost:5173/"
      }
    }
  }
}
```

## Real action log example

```json
{
  "action_id": "882dd990-19c0-46e5-902f-29fa292064b6",
  "execution_context": {
    "endpoint_context": {
      "identity": {
        "id_app_user": 5,
        "email": "hector.zuniga.luarte@gmail.com",
        "cod_home_entity": 2,
        "name_home_entity": "Globex Corporation",
        "cod_app_profile": 2,
        "name_app_profile": "ENTITY_ADMIN",
        "descrip_app_profile": "Administrador de entidad"
      },
      "client": {
        "system": "seedGen app",
        "environment": "dev"
      },
      "shared": {
        "scope_units": [
          2,
          6
        ]
      },
      "trace": true
    },
    "request_context": {
      "method": "GET",
      "path": "/user-menu",
      "url": "http://localhost:8000/user-menu",
      "query_params": {},
      "path_params": {},
      "body": {}
    },
    "technical_context": {
      "timestamp": {
        "local_formatted": "19.11.2026 22:49:40",
        "local": "2026-11-19T22:49:40.522187-03:00",
        "timezone": "America/Santiago",
        "utc": "2026-11-20T01:49:40.522187+00:00",
        "offset": -10800
      },
      "elapsed_time": {
        "value": 3.7383999999747175,
        "unit": "ms"
      },
      "http": {
        "client_ip": "127.0.0.1",
        "forwarded_for": null,
        "host": "localhost:8000",
        "scheme": "http",
        "http_version": "1.1",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36",
        "referer": "http://localhost:5173/"
      }
    }
  }
}
```
# Endpoint Execution and Observability

## Overview

seedGen provides a standardized endpoint execution mechanism through the `@seedgen()` decorator and `SeedGenEndpointExecutionManager`.

This mechanism separates the technical responsibilities associated with an HTTP request from the business logic implemented by individual endpoints.

Rather than requiring each endpoint to independently manage execution context, technical information, exception handling, and logging, seedGen provides a common execution lifecycle.

The endpoint remains responsible for its application-specific functionality, while the Engine manages the infrastructure required to execute and observe it.

## Execution Architecture

Endpoint execution is coordinated by the following components:

| Component | Responsibility |
|---|---|
| `@seedgen()` | Integrates the endpoint with the seedGen execution mechanism. |
| `SeedGenEndpointExecutionManager` | Coordinates execution context, request information, technical information, exception handling, and logging. |
| `ExecutionContext` | Groups the information associated with an endpoint execution. |
| `SeedGenLogger` | Records successful actions and execution errors. |
| `SeedGenAction` | Represents a successfully executed endpoint action. |
| `SeedGenError` | Represents an error associated with an endpoint execution. |

The conceptual execution flow is:

```text
HTTP Request
     │
     ▼
@seedgen()
     │
     ▼
SeedGenEndpointExecutionManager
     │
     ├── Validate Request
     │
     ├── Initialize Execution Context
     │
     ├── Capture Request Context
     │
     ├── Initialize Technical Context
     │
     ▼
Endpoint Execution
     │
     ├───────────────┐
     │               │
     ▼               ▼
  Success           Error
     │               │
     ▼               ▼
SeedGenAction   SeedGenError
     │               │
     └───────┬───────┘
             │
             ▼
       SeedGenLogger
             │
             ▼
       HTTP Response
```

The execution manager coordinates the technical lifecycle without taking ownership of the endpoint's business logic.

## The `@seedgen()` Decorator

The `@seedgen()` decorator connects an endpoint to the seedGen execution infrastructure.

It provides a standardized execution boundary around the endpoint, delegating technical execution management to `SeedGenEndpointExecutionManager`.

A seedGen endpoint must receive the FastAPI `Request` object as part of its parameters.

For example:

```python
@seedgen()
async def endpoint(
    request: Request,
):
    # Application-specific endpoint logic
    ...
```

The request is required because seedGen uses it to obtain HTTP information, access application state, and manage the execution lifecycle.

The decorator also provides the integration point for the application's configured `SeedGenLogger`.

The endpoint implementation remains responsible for its own application-specific operations.

## Execution Context

Every endpoint execution is associated with an `ExecutionContext`.

This context provides a consistent representation of the information required to understand and manage an execution.

It is composed of three independent contexts:

1. `EndpointContext`
2. `RequestContext`
3. `TechnicalContext`

The conceptual structure is:

```text
ExecutionContext
│
├── EndpointContext
│
├── RequestContext
│
└── TechnicalContext
```

Each context has a specific responsibility.

### Endpoint Context

`EndpointContext` contains application and execution information associated with the endpoint.

Its main components are:

| Property | Description |
|---|---|
| `identity` | Identity information associated with the authenticated execution. |
| `client` | Information identifying the client associated with the execution. |
| `shared` | Shared information available throughout the execution. |
| `trace` | Controls the availability of additional diagnostic information. |
| `environment` | Application environment in which the endpoint is executing. |

The endpoint context can carry authenticated identity and client information when available.

However, endpoint execution does not depend on authentication.

For public or unauthenticated endpoints, an empty endpoint context can be used as the initial context.

#### Application Environment

The application environment belongs to the API application instance, not to the authenticated client or its token.

It is provided through the FastAPI application state and incorporated into the endpoint context during execution.

For example, the application can define its environment as follows:

```python
api.state.seedgen_environment = settings.APP_CURRENT_ENV
```

The execution manager retrieves this value through the incoming request:

```python
request.app.state.seedgen_environment
```

This makes the environment available to both authenticated and public endpoints, independently of token contents.

### Request Context

`RequestContext` captures information associated with the incoming HTTP request.

It provides a technical representation of the request received by the endpoint, including information such as:

- HTTP method.
- Request URL.
- Query parameters.
- Path parameters.
- Request body.

The request context is captured at the beginning of the execution lifecycle.

This provides a consistent snapshot of the request independently of the business logic subsequently executed by the endpoint.

### Technical Context

`TechnicalContext` contains technical information associated with the endpoint execution.

It provides information such as:

- Execution timestamp.
- Elapsed execution time.
- Technical HTTP information.

The technical context is initialized when execution begins and finalized when the execution completes or an error is handled.

This information supports execution diagnostics and observability without requiring endpoints to implement their own timing or technical information management.

## Execution Lifecycle

`SeedGenEndpointExecutionManager` coordinates the technical lifecycle of an endpoint.

The process includes the following stages.

### 1. Request Validation

The execution manager verifies that the endpoint receives the required FastAPI `Request` object.

This request provides access to the information and application state required by the execution mechanism.

### 2. Context Initialization

The manager obtains the available `EndpointContext` or creates an empty context when no authenticated context is present.

It then captures the incoming request information and initializes the technical context.

The execution contexts are combined into a single `ExecutionContext` instance.

### 3. Endpoint Execution

The manager invokes the endpoint implementation.

At this stage, the endpoint executes its application-specific functionality.

The execution manager does not define business rules or determine how application data should be processed.

### 4. Successful Execution

When the endpoint completes successfully, seedGen creates a `SeedGenAction` containing a unique action identifier and the associated execution context.

The action is passed to `SeedGenLogger` for recording.

### 5. Error Handling

When an exception occurs, seedGen processes the error through its exception handling mechanisms.

Unexpected technical exceptions are converted into structured seedGen errors.

The technical context is finalized, and a `SeedGenError` is created with the information associated with the failed execution.

The error is then passed to `SeedGenLogger` for recording.

The execution mechanism preserves the distinction between successful endpoint execution and execution errors.

## Error Handling

seedGen provides a common mechanism for representing and handling endpoint execution errors.

Errors are represented through `SeedGenError`, which carries structured information associated with the failure.

The resulting error information can include:

- Public error information.
- Diagnostic information.
- The associated execution context.

The public and diagnostic information serve different purposes.

### Public Error Information

`error_public_information` contains information intended to be exposed to the API consumer.

It provides a consistent representation of the error, including HTTP status information and the associated public message.

### Diagnostic Information

`error_debug_information` contains technical information intended to support diagnosis and troubleshooting.

Its availability is subject to the application's trace and information exposure policies.

### Execution Context

`execution_context` associates the error with the endpoint execution that produced it.

This provides the information required to understand the circumstances in which the error occurred.

Sensitive information is filtered from structured diagnostic output and execution logs according to seedGen's filtering mechanisms.

## Observability and Logging

Endpoint execution observability is an integrated responsibility of the seedGen Engine.

`SeedGenLogger` records successful actions and execution errors independently.

The logger receives structured execution information from the execution mechanism rather than constructing endpoint contexts or interpreting business logic itself.

### Successful Actions

Successful endpoint executions are represented by `SeedGenAction`.

Each action contains:

- A unique `action_id`.
- The associated `ExecutionContext`.

The action identifier provides a unique reference for the recorded execution.

### Execution Errors

Failed executions are represented by `SeedGenError`.

The error record preserves the structured information required to understand and diagnose the failure.

### Log Organization

The logger maintains separate records for successful actions and execution errors.

Logs are stored as JSON Lines files, with each record serialized independently.

This format allows execution information to be recorded incrementally and inspected using standard JSON processing tools.

The logger organizes records into daily files and uses the configured application time zone.

Action and error logging are independent of the application's database and business persistence mechanisms.

### Sensitive Information

Before information is written to the logs, seedGen applies its sensitive-data filtering mechanisms.

This prevents configured sensitive information from being exposed through execution records or diagnostic output.

Logging and diagnostic exposure are separate concerns: the application's trace configuration controls diagnostic information availability, while action and error recording remain part of the execution observability mechanism.

## Transaction Coordination

Endpoint execution can involve database operations managed by SQLAlchemy `AsyncSession`.

seedGen supports transaction coordination through its endpoint execution integration.

When an `AsyncSession` is available, the execution mechanism can coordinate transaction completion:

- Commit after successful execution.
- Rollback when execution fails.

Database session handling is conditional on the presence of an `AsyncSession`. Endpoints that do not use database persistence do not need to provide one.

The application remains responsible for defining its database operations and persistence logic. seedGen provides the common execution and transaction coordination mechanisms.

## Separation of Responsibilities

The execution architecture follows a deliberate separation of concerns.

| Responsibility | Owner |
|---|---|
| HTTP request handling | FastAPI |
| Execution lifecycle coordination | seedGen Engine |
| Execution context management | seedGen Engine |
| Technical request information | seedGen Engine |
| Exception handling and conversion | seedGen Engine |
| Action and error logging | seedGen Engine |
| Business logic | API Application |
| Application authentication policies | API Application |
| Database models and domain operations | API Application |
| Persistence operations | API Application |

This separation prevents individual endpoints from having to reimplement common technical infrastructure.

It also ensures that the execution mechanism remains independent of the business domain of the consuming application.

## Summary

The seedGen endpoint execution mechanism provides a standardized technical lifecycle for API endpoints.

Through `@seedgen()` and `SeedGenEndpointExecutionManager`, the Engine coordinates execution contexts, request information, technical information, exception handling, transaction integration, and observability.

The application remains responsible for its business logic, while seedGen provides the common infrastructure required to execute and manage that logic consistently.

The result is a more structured, observable, and manageable endpoint execution model.
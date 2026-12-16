# Decorators

## Overview

seedGen provides decorators that integrate API endpoints with the Framework's execution and control mechanisms.

Decorators allow developers to incorporate common technical capabilities into endpoint implementations without embedding infrastructure concerns directly into application business logic.

The current decorators provide two main capabilities:

- Endpoint execution integration through `@seedgen()`.
- Execution constraints through `@at_least()`.

## Mandatory Request Parameter

Every endpoint managed by seedGen must explicitly receive FastAPI's `Request` object as a parameter.

This is a mandatory requirement, not an optional convention.

The `Request` object provides the entry point through which seedGen accesses the information required to manage endpoint execution, including:

- HTTP request information.
- Endpoint execution context.
- Application state.
- Application environment.
- Other request-associated execution information.

The execution mechanism uses this information to initialize and coordinate the endpoint execution lifecycle.

A valid seedGen endpoint must therefore include `request: Request` in its function signature.

For example:

```python
from fastapi import Request

@seedgen()
async def endpoint(
    request: Request,
):
    ...
```

An endpoint that does not declare the required `Request` parameter does not satisfy the seedGen endpoint execution contract.

The request parameter must be explicitly declared so that FastAPI can provide the actual request object and seedGen can access it during execution.

## `@seedgen()`

The `@seedgen()` decorator integrates an endpoint with the seedGen execution mechanism.

It establishes the execution boundary through which `SeedGenEndpointExecutionManager` coordinates the technical lifecycle of the endpoint.

Its responsibilities include:

- Initializing and managing the execution context.
- Capturing HTTP request information.
- Managing technical execution information.
- Handling and converting execution exceptions.
- Recording successful actions and execution errors.
- Coordinating transaction handling when an SQLAlchemy `AsyncSession` is available.

The decorator keeps these responsibilities outside the endpoint's business logic.

### Usage

```python
from fastapi import Request

from seedgen_core import seedgen


@seedgen()
async def endpoint(
    request: Request,
):
    # Endpoint-specific business logic
    ...
```

The decorator is applied to the endpoint function and does not require the developer to implement the underlying execution management mechanisms.

### Endpoint Parameters

In addition to `Request`, an endpoint can declare the parameters required by its application-specific functionality.

FastAPI remains responsible for providing the corresponding request parameters and dependencies.

The mandatory `Request` parameter provides seedGen with access to the underlying HTTP request and application context.

## `@at_least()`

The `@at_least()` decorator provides an execution control mechanism that defines a minimum execution duration.

It allows developers to establish a minimum time constraint without incorporating timing logic directly into endpoint business operations.

### Usage

```python
@at_least(1500)
async def endpoint(
    request: Request,
):
    ...
```

The argument specifies the minimum execution duration in milliseconds.

For example:

```python
@at_least(1500)
```

defines a minimum execution duration of 1500 milliseconds.

This mechanism allows execution constraints to be expressed declaratively through a decorator rather than implemented independently within each endpoint.

## Combining Decorators

Decorators can be combined when an endpoint requires both standardized execution management and an execution constraint.

For example:

```python
from fastapi import Request

from seedgen_core import at_least, seedgen


@seedgen()
@at_least(1500)
async def endpoint(
    request: Request,
):
    # Endpoint-specific business logic
    ...
```

Each decorator retains its own responsibility:

- `@seedgen()` integrates the endpoint with the seedGen execution mechanism.
- `@at_least()` applies the configured minimum execution duration.

The mandatory `Request` parameter remains required regardless of which decorators are applied.

## Design Principles

seedGen decorators follow a deliberate separation of responsibilities:

- **Explicit execution contract** — Endpoints must declare the required FastAPI `Request` parameter.
- **Separation of concerns** — Technical execution mechanisms remain outside application business logic.
- **Declarative control** — Execution constraints can be defined through decorators.
- **Consistency** — Common endpoint behavior is provided through reusable mechanisms.

Decorators are intended to simplify endpoint implementation while preserving explicit control over how endpoints are structured and executed.

## Summary

seedGen decorators provide a declarative interface for integrating endpoints with common Framework mechanisms.

`@seedgen()` establishes the standardized endpoint execution boundary, while `@at_least()` provides minimum execution duration control.

Every seedGen endpoint must explicitly declare FastAPI's `Request` object as a parameter. This requirement ensures that the Engine has access to the information needed to manage the endpoint execution lifecycle.
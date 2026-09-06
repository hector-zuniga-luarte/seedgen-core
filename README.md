# seedGen Core

Technical core of the **seedGen** framework.

`seedgen-core` provides the fundamental capabilities required to execute and manage endpoints built on seedGen, keeping technical responsibilities separate from business logic and consuming applications.

## Purpose

The purpose of seedGen Core is to provide a common, application-independent foundation for building APIs under a consistent, observable, and manageable architecture.

The fundamental principle of the project is:

> **You should only build machines you can manage.**

## Responsibilities

seedGen Core provides generic capabilities such as:

* Endpoint execution and management.
* IVPPR execution lifecycle.
* Execution contexts.
* Technical request information.
* Execution time measurement.
* Error handling and representation.
* Token management.
* Endpoint discovery and loading.
* Common infrastructure for observability and traceability.

## Architecture

seedGen Core **does not contain business logic** and does not know the applications that use it.

The conceptual separation is:

```text
┌──────────────────────────────┐
│       Client Application     │
│                              │
│  • Authentication            │
│  • Users                     │
│  • Business rules            │
│  • Domain data               │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│         seedGen Core         │
│                              │
│  • Execution                 │
│  • Contexts                  │
│  • IVPPR                     │
│  • Errors                    │
│  • Tokens                    │
│  • Observability             │
│  • Common infrastructure     │
└──────────────────────────────┘
```

Consuming applications can use and configure seedGen Core without Core needing to know which application is using it.

## Execution Context

seedGen uses an execution context composed of different types of information:

* **Endpoint Context**: identity and endpoint-specific context.
* **Shared Context**: information shared throughout the execution.
* **Request Context**: information associated with the incoming request.
* **Technical Context**: technical information about the execution.

This separation keeps business information distinct from the information required to technically manage an execution.

## IVPPR

seedGen endpoints can organize their execution through the following lifecycle:

```text
INIT
  ↓
VALIDATE
  ↓
PROCESS
  ↓
PERSIST
  ↓
RESPOND
```

IVPPR defines a consistent way to structure endpoint processing while keeping the underlying technology outside the main business logic.

## `@seedgen` Decorator

The `@seedgen` decorator integrates an endpoint with the seedGen execution mechanism.

Its responsibility is to provide Core capabilities such as context management and execution observability.

The endpoint-specific logic remains the responsibility of the application implementing it.

## Tokens

seedGen Core provides the infrastructure for creating and validating tokens used to transport the context required by an execution.

User authentication belongs to the client application.

Core receives and processes the authenticated context but does not define the authentication policies of individual applications.

## Configuration

seedGen Core provides default configuration values.

Consuming applications can override these values according to their own requirements, without Core needing to know which application is consuming it.

Examples include:

* Time zone.
* Date and time formats.
* Token configuration.
* Technical execution parameters.

## Project Structure

The main source code is located under:

```text
src/
└── seedgen_core/
```

Tests and simulation applications used during development are located under:

```text
api_test/
```

## Project Status

seedGen Core is under active development.

The architecture is built incrementally, validating each component before incorporating it into the whole.

## Philosophy

seedGen does not aim to hide complexity behind a large number of abstractions.

The intention is to build **small, explicit, manageable machines**, where each component has a clear responsibility and can be understood and tested independently.

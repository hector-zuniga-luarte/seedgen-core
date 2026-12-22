# Architecture

## Overview

seedgen-core is a wrapper for building FastAPI REST APIs. It provides reusable mechanisms for discovering, compiling, and executing API endpoints through a modular application structure and a standardized execution model.

It separates technical execution responsibilities from application-specific functionality. seedGen Core provides the mechanisms required to organize and manage API execution, while each application remains responsible for its own business logic and domain-specific behavior.

The fundamental principle behind seedGen is:

> **You should only build machines you can manage.**

The intention is to provide an architecture in which responsibilities are explicit, execution is standardized, and the underlying mechanisms can be understood, monitored, and controlled.

## Core Components

seedGen Core is organized around its reusable mechanisms and an operational component called the Engine.

### seedGen Core

seedGen Core provides the technical mechanisms and conventions used to build and execute API applications.

It establishes the common capabilities that applications can use without requiring them to implement their own endpoint execution infrastructure.

### Engine

The Engine is the operational component responsible for interpreting, compiling, and coordinating API application execution through a set of integrated mechanisms.

These mechanisms include:

- **API Compiler** — Discovers and compiles the API application structure.
- **Endpoint Execution and Observability** — Manages endpoint execution, execution contexts, error handling, and observability.
- **IVPPR Processing** — Provides a standardized five-stage endpoint processing methodology.
- **Input and Output** — Provides common mechanisms for handling endpoint input and structured output.
- **Token Factory** — Provides token generation and validation mechanisms.
- **Execution Control** — Provides mechanisms for controlling endpoint execution through decorators.

Together, these mechanisms provide the technical capabilities required by applications built with seedGen Core.
## API Application Architecture

An API application is the main construction unit in seedGen.

Each application is organized into modules, and each module contains the endpoints that implement its functionality.

The API Compiler discovers this structure and integrates the resulting endpoints into the FastAPI application.

The conceptual organization is:

```text
seedGen Core
│
└── Engine
    │
    ├── API Compiler
    ├── Endpoint Execution and Observability
    ├── IVPPR Processing
    ├── Input and Output
    ├── Token Factory
    └── Execution Control
            │
            ▼
      API Application
            │
            ├── Module
            │     ├── Endpoint
            │     └── Endpoint
            │
            ├── Module
            │     ├── Endpoint
            │     └── Endpoint
            │
            └── Application Logic
```

This organization provides a consistent structure for developing applications while keeping their implementation independent of the internal mechanisms of the Engine.

## Separation of Responsibilities

seedGen establishes a clear separation between Core infrastructure and application-specific responsibilities.

### seedGen Core

seedGen Core provides common technical capabilities, including:

- API application discovery and compilation.
- Standardized endpoint execution.
- Execution context management.
- Technical request information.
- Execution time measurement.
- Error handling and representation.
- Token generation and validation.
- Execution observability and traceability.

These capabilities are independent of the business domain of the consuming application.

### API Application

The application developer remains responsible for implementing application-specific functionality, including:

- Authentication policies and authorization rules.
- User and identity management.
- Business rules and processes.
- Domain entities and data.
- Application-specific configuration.
- Integration with external services.

seedGen Core provides the mechanisms required to support these responsibilities without defining their business behavior.

An application can therefore use and configure seedGen without Core needing to know the application's domain or business logic.

## Endpoint Execution Architecture

Endpoint execution is one of the central responsibilities of the Engine.

Rather than requiring every endpoint to implement its own technical execution infrastructure, seedGen provides a common execution mechanism through the `@seedgen()` decorator.

This mechanism coordinates the endpoint execution lifecycle and provides common capabilities such as:

- Execution context management.
- HTTP request information.
- Technical execution information.
- Exception handling and conversion.
- Execution time measurement.
- Structured action and error logging.

This approach keeps technical execution responsibilities separate from the business logic implemented by individual endpoints.

The details of this mechanism are covered in [Endpoint Execution](03_endpoint_execution.md).

## Processing Methodology

seedGen provides the IVPPR methodology as a standardized way to organize endpoint processing.

Its five stages are:

1. **Init** — Initializes the execution and prepares the required context.
2. **Validate** — Validates input data and execution conditions.
3. **Process** — Executes application-specific business logic.
4. **Persist** — Handles persistence operations.
5. **Respond** — Builds the endpoint response.

This methodology provides a consistent processing structure while allowing each application to implement its own business behavior.

See [IVPPR Processing](05_ivppr.md) for details.

## Design Philosophy

seedGen does not aim to hide complexity behind a large number of abstractions.

Its purpose is to provide a small, explicit, and manageable set of mechanisms, each with a clearly defined responsibility.

Core is designed around the following principles:

- **Clear responsibilities** — Each component has a defined purpose.
- **Separation of concerns** — Technical infrastructure remains separate from business logic.
- **Consistency** — Applications share common development and execution mechanisms.
- **Observability** — Endpoint execution and errors are represented through structured information.
- **Manageability** — The architecture should remain understandable, controllable, and maintainable.

The goal is not to replace the underlying technologies or impose unnecessary abstractions. It is to provide a consistent set of mechanisms for coordinating them.

Ultimately, seedGen aims to make API applications easier to build, understand, and manage.

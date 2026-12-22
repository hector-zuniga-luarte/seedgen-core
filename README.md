# seedGen Core

### A wrapper for building FastAPI REST APIs

`seedgen-core` provides a structured foundation for building FastAPI REST APIs through a modular architecture, an API compiler, and a standardized endpoint execution model.

It establishes conventions and reusable mechanisms for organizing, compiling, executing, and observing API endpoints, while leaving application-specific functionality and business logic under the developer's control.

> **You should only build machines you can manage.**

## Purpose

The purpose of seedGen is to provide a consistent and manageable development structure for API applications.

It does not replace FastAPI or attempt to hide its underlying mechanisms. Instead, it extends the development process with explicit conventions and integrated capabilities that help developers build APIs that are easier to understand, control, and maintain.

## Core Capabilities

### API Compiler

Discovers and compiles the API application structure, identifying modules and endpoints and integrating them into FastAPI.

### Endpoint Execution

Provides a standardized execution lifecycle, coordinating execution context, request information, technical information, exception handling, and structured logging.

### IVPPR Processing

Organizes endpoint execution into five explicit stages:

1. **Init** — Initializes execution and prepares context.
2. **Validate** — Validates input data and execution conditions.
3. **Process** — Executes application business logic.
4. **Persist** — Handles persistence operations.
5. **Respond** — Builds the endpoint response.

### Input and Output

Provides standardized mechanisms for handling endpoint input, structured responses, and error information.

### Token Factory

Provides token generation and validation mechanisms for authenticated requests, including execution identity and contextual information.

Authentication and authorization policies remain the responsibility of the consuming application.

### Execution Control

Provides decorators such as `@at_least` to define execution constraints independently of business logic.

## Architecture

A seedGen API application is organized into modules containing endpoints.

The core provides the mechanisms required to discover, compile, and execute those endpoints. The consuming application remains responsible for:

- Authentication and authorization policies.
- User and identity management.
- Business rules and processes.
- Data models and persistence.
- Application-specific configuration.
- External service integrations.

This separation keeps the core independent of the application's business domain.

## Installation

seedGen Core requires Python 3.13.

Install the stable release:

```bash
pip install seedgen-core==0.1.0
```

The package declares its runtime dependencies, which pip installs automatically.

## Getting Started

The recommended starting point is **seedgen-api-base**, the common application foundation for building seedGen APIs.

It provides a functional FastAPI application configured to use seedGen Core, including application setup, API compilation, authentication, and an initial `Examples` catalog.

Download the [seedgen-api-base application](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/03_base/seedgen-api-base.zip) and follow the [Installation Guide](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/01_installation.md).

## Seeds

Seeds are domain-specific example catalogs organized according to the seedGen application standard. They extend the common application foundation with examples for different business domains and scenarios.

See the [Seeds Catalog](https://github.com/hector-zuniga-luarte/seedgen-core/tree/main/docs/04_seeds) for more information.

## Documentation

Documentation is organized into two groups.

### Concepts

| Document | Description |
|---|---|
| [Architecture](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/01_architecture.md) | Core architecture and separation of responsibilities. |
| [API Compiler](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/02_api_compiler.md) | Application discovery and compilation. |
| [Endpoint Execution](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/03_endpoint_execution.md) | Execution lifecycle and context management. |
| [Decorators](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/04_decorators.md) | Endpoint decorators and execution controls. |
| [IVPPR](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/05_ivppr.md) | The five-stage processing methodology. |
| [Input and Output](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/06_input_output.md) | Request handling and structured responses. |
| [Token Factory](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/01_concepts/07_token_factory.md) | Token generation and validation. |

### Implementation

| Document | Description |
|---|---|
| [Installation](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/01_installation.md) | Installing Core and the common base application. |
| [Application Setup](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/02_application_setup.md) | Configuring and initializing a FastAPI application. |
| [API Structure](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/03_api_structure.md) | Organizing modules, resources, and endpoints. |
| [First Endpoint](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/04_first_endpoint.md) | Implementing a working endpoint. |
| [Growing the API](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/02_implementation/05_growing_the_api.md) | Extending the application and organizing development work. |

## Project Philosophy

seedGen favors explicit structures, small mechanisms, and clearly defined responsibilities.

Its goal is not to abstract every possible problem, but to provide a development foundation that remains understandable, controllable, and manageable as an API grows.

## License

Distributed under the [MIT License](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/LICENSE).

## Author

**Héctor Zúñiga Luarte**
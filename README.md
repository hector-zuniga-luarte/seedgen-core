# seedGen

### A Modular API Development Framework Built on FastAPI

seedGen is a modular API development framework built on FastAPI, designed to define, compile, and execute complete API applications through a structured, self-documenting architecture, standardized processing methodologies, and integrated execution mechanisms.

Its purpose is to provide a consistent development structure, separating application organization and business logic from the mechanisms responsible for API compilation, endpoint execution, processing, and observability.

> **You should only build machines you can manage.**

## Purpose

seedGen provides a common, application-independent foundation for building APIs under a consistent, observable, and manageable architecture.

It does not aim to hide complexity behind a large number of abstractions or replace the underlying technologies. Instead, it provides a focused set of mechanisms with clearly defined responsibilities, allowing developers to build API applications that are easier to understand, control, and maintain.

## Core Concepts

seedGen is organized around two fundamental concepts:

- **Framework:** The structural and methodological foundation used to build API applications.
- **Engine:** The operational core responsible for interpreting, compiling, and coordinating API application execution.

An API application is the main construction unit. It is organized into modules, which contain the endpoints that implement the application's functionality.

The Engine provides the technical mechanisms required to manage these applications, while developers remain responsible for their application-specific functionality and business logic.

## Key Features

### API Compiler

Discovers and compiles the API application structure, identifying its modules and endpoints and generating the corresponding FastAPI integration and API documentation.

### Endpoint Execution and Observability

Provides a standardized execution mechanism for endpoints, automatically managing execution context, technical information, exception handling, and structured logging.

Successful actions and execution errors are recorded independently, providing a consistent execution history.

### IVPPR Processing Methodology

Provides a standardized endpoint processing methodology organized into five stages:

1. **Init** — Initializes the execution and prepares the required context.
2. **Validate** — Validates input data and execution conditions.
3. **Process** — Executes the application business logic.
4. **Persist** — Handles persistence operations.
5. **Respond** — Builds the endpoint response.

### Input and Output Mechanisms

Provides standardized mechanisms for handling endpoint input and output, including structured responses and consistent error information.

### Token Factory

Provides token generation and validation mechanisms required to carry execution identity and contextual information across authenticated requests.

Authentication policies remain the responsibility of the consuming application.

### Execution Control

Provides execution control mechanisms through decorators such as `@at_least`, allowing developers to define execution constraints without embedding those controls into business logic.

## Architecture

seedGen establishes a clear separation between framework infrastructure and application-specific responsibilities.

The Framework provides common technical capabilities, while each consuming application implements its own:

- Authentication and authorization policies.
- User and identity management.
- Business rules and processes.
- Domain entities and data.
- Application-specific configuration.
- External service integrations.

The conceptual architecture is:

```text
seedGen Framework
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
            ├── Modules
            │     └── Endpoints
            │
            └── Business Logic
```

This separation allows applications to use and configure seedGen without the Framework needing to know their business domain.

See [Architecture](docs/architecture.md) for a detailed explanation.

## Installation

seedGen requires Python 3.13.

Install the package using pip:

```bash
pip install seedgen-core
```

### Requirements

- Python >= 3.13, < 3.14
- FastAPI
- python-jose
- SQLAlchemy

## Getting Started

A seedGen application is built by organizing its API endpoints into modules and allowing the API Compiler to discover and compile the application structure.

The developer is responsible for implementing application-specific functionality and business logic.

seedGen provides the integrated mechanisms required to manage the API execution lifecycle.

A complete reference application, including installation instructions and a working endpoint, is available in the `examples` directory.

## Execution Model

seedGen provides a standardized execution lifecycle for endpoints.

The execution mechanism coordinates:

- Endpoint execution.
- Execution context creation.
- HTTP request information.
- Technical execution information.
- Exception handling and conversion.
- Successful action and error logging.

Each execution is associated with an execution context containing three main components:

| Component | Responsibility |
|---|---|
| Endpoint Context | Identity, client information, shared data, trace configuration, and application environment. |
| Request Context | HTTP request information, including method, URL, parameters, and body. |
| Technical Context | Execution timestamp, elapsed time, and technical HTTP information. |

This context provides a consistent representation of endpoint executions, regardless of whether the request is authenticated or public.

## Structured Execution Responses

seedGen uses structured response information to provide consistent error handling and execution diagnostics.

An error response can contain:

- `error_public_information`: Information intended to be exposed to the API consumer.
- `error_debug_information`: Technical diagnostic information, subject to the application's trace and exposure policies.
- `execution_context`: The context associated with the endpoint execution.

Sensitive information is filtered from execution logs and structured diagnostic output.

## Documentation

The technical documentation is organized into the following topics:

| Document | Description |
|---|---|
| [Architecture](docs/architecture.md) | Framework architecture, core concepts, and separation of responsibilities. |
| [API Compiler](docs/api-compiler.md) | API application discovery and compilation. |
| [Endpoint Execution](docs/endpoint-execution.md) | Endpoint lifecycle, execution contexts, and observability. |
| [Decorators](docs/decorators.md) | Available decorators and execution controls. |
| [IVPPR Processing](docs/ivppr.md) | The standardized five-stage processing methodology. |
| [Input and Output](docs/input-output.md) | Endpoint input handling and structured responses. |
| [Token Factory](docs/token-factory.md) | Token generation and execution context. |

## Project Philosophy

seedGen does not aim to provide an abstraction for every possible problem.

Its intention is to build small, explicit, and manageable mechanisms, where each component has a clear responsibility and can be understood and tested independently.

The result is a consistent foundation for developing API applications without sacrificing control over their architecture or implementation.

## License

seedGen is distributed under the MIT License.

See [LICENSE](LICENSE) for details.

## Author

**Héctor Zúñiga Luarte**
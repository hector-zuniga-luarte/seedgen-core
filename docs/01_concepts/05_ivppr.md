# IVPPR Processing

## Overview

IVPPR is the standardized processing methodology provided by seedGen Core for structuring endpoint execution.

The name represents five sequential stages:

1. **Init** – Initialize the execution and prepare the required data.
2. **Validate** – Validate the input and the conditions required for processing.
3. **Process** – Execute the application logic and produce structured results.
4. **Persist** – Persist the data produced by the processing stage.
5. **Respond** – Build and return the endpoint response.

The methodology separates responsibilities into explicit stages while providing a consistent execution flow.

IVPPR is implemented through the `seedgen_execute()` function. The API application defines the logic for each stage, while seedGen Core coordinates their execution.

## Execution Flow

The five stages are executed sequentially:

```text
                 seedgen_execute()
                        |
                        v
                     INIT
                        |
                        v
                    VALIDATE
                        |
                        v
                    PROCESS
                        |
                        |
                        v
                  ProcessResult
                   /         \
                  /           \
                 v             v
              PERSIST        RESPOND
                 |             |
                 |             v
                 |       SeedGenResponse
                 |             |
                 v             v
              Database      HTTP Response
```

The first three stages prepare and execute the application logic. The `ProcessResult` produced by `process()` establishes the boundary between processing and the final stages.

Both `persist()` and `respond()` receive the same `ProcessResult` instance.

## The Request State as a Processing Context

One of the central aspects of IVPPR is the use of FastAPI's `request.state` to share data between the initial processing stages.

The `init()`, `validate()`, and `process()` callbacks do not receive arguments from `seedgen_execute()`. Instead, they can access the current request through the `Request` object captured by the endpoint function.

The `request.state` object provides request-scoped storage, allowing the application to prepare, retain, and retrieve information throughout the initial stages.

For example, an endpoint may initialize its processing context as follows:

```python
async def init() -> None:
    request.state.data = await request.json()
    request.state.app_user = await load_app_user()
    request.state.entity = await load_entity()
    request.state.app_profile = await load_app_profile()
```

Subsequent stages can access the information prepared during initialization:

```python
async def validate() -> None:
    data = request.state.data
    app_user = request.state.app_user

    # Validate input and execution conditions.
```

The processing stage can then use the same context:

```python
async def process() -> ProcessResult:
    app_user = request.state.app_user
    entity = request.state.entity
    app_profile = request.state.app_profile

    # Execute application logic.

    return ProcessResult(
        persist={},
        respond={},
    )
```

This approach provides several benefits:

- **Request isolation:** Each HTTP request has its own state.
- **Shared execution context:** Initial stages can exchange data without expanding callback signatures.
- **Explicit responsibilities:** Data preparation and validation remain separate from the final processing result.
- **Controlled data flow:** The final stages receive a structured result rather than relying on arbitrary request state.

`request.state` is intended for information needed during the initial processing stages. The `ProcessResult` is the explicit handoff mechanism for persistence and response generation.

## ProcessResult

The processing stage returns a `ProcessResult` instance containing two independent data structures:

```python
ProcessResult(
    persist={},
    respond={},
)
```

These fields establish two distinct outputs:

| Field | Purpose |
|---|---|
| `persist` | Contains the data required by the persistence stage. |
| `respond` | Contains the data required to construct the endpoint response. |

This separation is fundamental to IVPPR.

The application can produce information that must be stored without exposing it in the HTTP response. Conversely, response data does not necessarily need to be persisted.

The two structures allow the application to control these concerns independently.

### Persistence Result

`ProcessResult.persist` contains the information required by the `persist()` stage.

It may include database records, values to be updated, relationships to be created, or other information required to complete the operation.

The persistence stage can also enrich this structure with values generated during persistence, such as database-generated identifiers.

Because the same `ProcessResult` instance is subsequently passed to `respond()`, those values can be used when constructing the final response.

### Response Result

`ProcessResult.respond` contains the information required by the `respond()` stage.

It represents the application-level output that will be used to construct the endpoint's response schema.

This structure is independent of the persistence requirements. The application decides which information is appropriate to return to the client.

## The Five Stages

### 1. Init

The initialization stage prepares the data required by the endpoint.

Typical responsibilities include:

- Reading request input.
- Retrieving authenticated user information.
- Loading application entities and configuration.
- Preparing the data required by subsequent stages.
- Storing the resulting context in `request.state`.

The initialization stage does not produce a `ProcessResult`.

Its purpose is to establish the execution context required by validation and processing.

### 2. Validate

The validation stage verifies that the request input and the conditions required for the operation are valid.

Typical responsibilities include:

- Validating input data.
- Checking business rules.
- Verifying the existence and availability of required resources.
- Checking permissions and execution conditions.

If validation fails, the application can raise a seedGen error using `raise_seedgen_error()`.

An exception interrupts the IVPPR sequence. Subsequent stages are not executed.

Validation does not produce a `ProcessResult`.

### 3. Process

The processing stage executes the endpoint's main application logic.

It uses the information prepared in `request.state` and performs the operation required by the endpoint.

Its main responsibility is to produce a `ProcessResult` containing the two structured outputs:

- `persist`: data required for persistence.
- `respond`: data required for the HTTP response.

Example:

```python
async def process() -> ProcessResult:
    app_user = request.state.app_user
    entity = request.state.entity

    # Execute application logic.

    result_persist = {
        # Data required for persistence.
    }

    result_respond = {
        # Data required for the response.
    }

    return ProcessResult(
        persist=result_persist,
        respond=result_respond,
    )
```

The processing stage does not need to perform the final persistence or construct the HTTP response. Those responsibilities belong to the following stages.

### 4. Persist

The persistence stage receives the `ProcessResult` produced by `process()`.

Its responsibility is to persist the information contained in `ProcessResult.persist`.

Example:

```python
async def persist(result: ProcessResult) -> None:
    data = result.persist

    # Persist the required data.
```

Depending on the operation, persistence may also enrich `result.persist` with values generated during the operation.

For example, a database-generated identifier can be added to the persistence result and subsequently used by the response stage.

The persistence stage does not return a new `ProcessResult`.

### 5. Respond

The response stage receives the same `ProcessResult` instance, after the persistence stage has completed successfully.

Its responsibility is to construct and return the endpoint's `SeedGenResponse`.

Example:

```python
async def respond(result: ProcessResult) -> SeedGenResponse:
    return SeedGenResponse(
        data=result.respond,
    )
```

The response stage can use both `result.persist` and `result.respond` when necessary.

This is particularly useful when the response requires values generated during persistence, such as newly assigned database identifiers.

The final response is constructed according to the endpoint's response schema and the application's requirements.

## seedgen_execute()

The `seedgen_execute()` function coordinates the five stages.

Its signature is:

```python
async def seedgen_execute(
    *,
    init: Callable[[], Awaitable[None]],
    validate: Callable[[], Awaitable[None]],
    process: Callable[[], Awaitable[ProcessResult]],
    persist: Callable[[ProcessResult], Awaitable[None]],
    respond: Callable[[ProcessResult], Awaitable[SeedGenResponse]],
) -> SeedGenResponse:
```

The stages must be provided as named arguments:

```python
response = await seedgen_execute(
    init=init,
    validate=validate,
    process=process,
    persist=persist,
    respond=respond,
)
```

The execution sequence is:

```python
await init()
await validate()

process_result = await process()

await persist(process_result)

return await respond(process_result)
```

This sequence is deliberately explicit.

The first three callbacks do not receive parameters from the orchestrator. The application can use the request-scoped context to share the information they need.

The final two callbacks receive the `ProcessResult` returned by `process()`. This establishes a clear contract between processing, persistence, and response generation.

If an exception interrupts a stage, the remaining stages are not executed.

## Complete Endpoint Example

The following example illustrates how an endpoint can implement the IVPPR methodology:

```python
from fastapi import Request

from seedgen_core import seedgen_execute
from seedgen_core import ProcessResult
from seedgen_core import SeedGenResponse


@seedgen()
async def endpoint(request: Request) -> SeedGenResponse:

    async def init() -> None:
        request.state.data = await request.json()
        request.state.app_user = await load_app_user()

    async def validate() -> None:
        data = request.state.data
        app_user = request.state.app_user

        # Validate input and execution conditions.

    async def process() -> ProcessResult:
        app_user = request.state.app_user
        data = request.state.data

        # Execute application logic.

        result_persist = {}
        result_respond = {}

        return ProcessResult(
            persist=result_persist,
            respond=result_respond,
        )

    async def persist(result: ProcessResult) -> None:
        # Persist result.persist.

        pass

    async def respond(result: ProcessResult) -> SeedGenResponse:
        return SeedGenResponse(
            data=result.respond,
        )

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
```

The example is intentionally minimal. The actual implementation of each stage belongs to the API application and depends on the operation being performed.

## Design Principles

IVPPR establishes a consistent processing methodology based on a few fundamental principles:

**Separation of responsibilities**

Each stage has a defined purpose. Initialization, validation, processing, persistence, and response generation are not mixed into a single operation.

**Request-scoped context**

`request.state` provides a controlled mechanism for sharing information between the initial stages without relying on global state or expanding callback signatures.

**Structured processing output**

`ProcessResult` explicitly separates persistence data from response data, making the boundary between application processing and its final effects clear.

**Independent persistence and response**

The application controls what is stored and what is exposed to the client. These outputs are related when necessary, but they are not required to contain the same information.

**Explicit execution sequence**

The orchestrator executes the five stages in a predictable order. Each stage is responsible for its own work, while seedGen Core coordinates the overall process.

## Conclusion

IVPPR provides a standardized way to organize endpoint processing without imposing application-specific business logic.

The API application defines what each stage does. seedGen Core provides the execution mechanism that coordinates them.

The combination of request-scoped state and structured processing results establishes two clear data-flow boundaries:

- `request.state` supports information sharing during initialization, validation, and processing.
- `ProcessResult` transfers the processing output to persistence and response generation.

This keeps endpoint execution explicit, structured, and manageable.

## Best Practices for IVPPR

IVPPR provides a consistent execution structure. Its effectiveness, however, also depends on how the application uses that structure.

The following practices are recommended to build clear, maintainable, and well-organized endpoints.

### Business Object Preparation and Validation

`Init` provides a natural place to retrieve and prepare business objects and the information required by an operation.

`Validate` ensures that the input, prepared objects, and execution conditions meet the requirements of the operation before processing begins.

This establishes a clean boundary: **objects and conditions must pass validation before they are used by the main processing logic.**

As a result, `Process` can focus on application logic, working with a prepared and validated execution context.

### General Practices

- **Order:** Keep responsibilities in their appropriate execution stages.
- **Semantics:** Use names and structures that express business meaning.
- **Clarity:** Make execution flow and decisions easy to understand.
- **Abstraction:** Work with meaningful concepts instead of unnecessary implementation details.
- **Cohesion:** Keep related responsibilities together.
- **Explicitness:** Make persistence, response, and execution decisions visible.

IVPPR supports these practices through its explicit stages, request-scoped context, and structured processing results. It does not enforce a particular programming paradigm or internal application design. Developers remain free to choose the implementation approach that best fits their requirements.

### A Practical Reference

The implementation of seedGen Core itself provides a practical example of these principles in use.

Its components, abstractions, responsibilities, and execution mechanisms demonstrate how a software project can apply the same practices that IVPPR encourages.

**IVPPR provides the structure. Good practices determine how that structure is used.**


# A Software Development Philosophy

## **Code should not only work; it should also be understandable.**

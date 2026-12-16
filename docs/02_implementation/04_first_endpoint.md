# First Endpoint

This document demonstrates how to implement an endpoint using `seedgen-core`.

The example retrieves men's singles Grand Slam results for a given year. It illustrates the main components of a seedGen endpoint, including its structure, schemas, decorators, execution flow and response handling.

## 1. Endpoint structure

Create the following directory structure inside the application module:

```text
tennis-api/
├── _resources/
│   └── grand_slams.py
│
└── private/
    └── service/
        └── grand-slam-results/
            └── get/
                ├── endpoint.py
                └── schemas.py
```

Each endpoint has its own directory and implementation files.

The API Compiler discovers the endpoint automatically based on its location. No manual router registration is required.

## 2. Response schema

Create `schemas.py`:

```python
from seedgen_core.endpoint.response.seedgen_response import SeedGenResponse


class GrandSlamResultsResponse(SeedGenResponse):
    year: int
    grand_slams: list[dict]

    @classmethod
    def example(cls) -> dict:
        return {
            "http_status_code": 200,
            "http_status_description": "HTTP_200_OK",
            "year": 2024,
            "grand_slams": [
                {
                    "year": 2024,
                    "tournament": "Australian Open",
                    "winner": "Jannik Sinner",
                    "runner_up": "Daniil Medvedev",
                    "score": "3-6, 3-6, 6-4, 6-4, 6-3",
                }
            ],
        }
```

Response schemas inherit from `SeedGenResponse`.

The `example()` class method is mandatory and provides an example response for the schema and its OpenAPI documentation.

## 3. Endpoint implementation

Create `endpoint.py`:

```python
from fastapi import APIRouter, Depends, Query, Request, status

from seedgen_core.compiler.routers.endpoint_route import EndpointRoute
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_seedgen_error import raise_seedgen_error
from seedgen_core.endpoint.response.types import (
    STANDARD_ERROR_RESPONSES,
    STANDARD_RESPONSES,
)
from seedgen_core.endpoint.dependencies.endpoint_context_dependency import (
    get_endpoint_context,
)
from seedgen_core.execution.endpoint.process_result import ProcessResult
from seedgen_core.execution.endpoint.seedgen_endpoint import seedgen_execute
from seedgen_core.execution.endpoint.at_least import at_least
from seedgen_core.execution.manager.seedgen_endpoint_execution_manager import seedgen

from ....._resources.grand_slams import GRAND_SLAMS

from .schemas import GrandSlamResultsResponse


ROUTE = EndpointRoute.route(__file__)

SUCCESS_STATUS_CODE = status.HTTP_200_OK

SUMMARY = "Retrieve Grand Slam results by year."
DESCRIPTION = "Retrieves men's singles Grand Slam final results for a given year."

router = APIRouter()


@router.get(
    ROUTE,
    response_model=GrandSlamResultsResponse,
    status_code=SUCCESS_STATUS_CODE,
    summary=SUMMARY,
    description=DESCRIPTION,
    responses={
        **STANDARD_ERROR_RESPONSES,
        SUCCESS_STATUS_CODE: {
            **STANDARD_RESPONSES[SUCCESS_STATUS_CODE],
            **GrandSlamResultsResponse.openapi_response(),
        },
    },
)
@at_least(min_duration_ms=500)
@seedgen()
async def read_grand_slam_results(
    request: Request,
    year: int = Query(default=2000, ge=2000),
    endpoint_context: EndpointContext = Depends(get_endpoint_context),
) -> GrandSlamResultsResponse:

    async def init() -> None:
        pass

    async def validate() -> None:
        grand_slams = [
            grand_slam
            for grand_slam in GRAND_SLAMS
            if grand_slam["year"] == year
        ]

        if not grand_slams:
            raise_seedgen_error(
                http_status_code=status.HTTP_404_NOT_FOUND,
                message="Grand Slam results not found.",
                debug_message=f"No Grand Slam results were found for year {year}.",
            )

        request.state.grand_slams = grand_slams

    async def process() -> ProcessResult:
        return ProcessResult(
            persist={},
            respond={
                "year": year,
                "grand_slams": request.state.grand_slams,
            },
        )

    async def persist(result: ProcessResult) -> None:
        pass

    async def respond(result: ProcessResult) -> GrandSlamResultsResponse:
        return GrandSlamResultsResponse(**result.respond)

    return await seedgen_execute(
        init=init,
        validate=validate,
        process=process,
        persist=persist,
        respond=respond,
    )
```

## 4. Understanding the endpoint

### Route generation

```python
ROUTE = EndpointRoute.route(__file__)
```

The route is generated automatically from the endpoint's directory structure.

The HTTP method is declared through the FastAPI decorator:

```python
@router.get(ROUTE)
```

The compiler discovers the router and incorporates it into the application.

### Endpoint decorators

```python
@at_least(min_duration_ms=500)
@seedgen()
```

`@seedgen()` integrates the endpoint with the seedGen execution manager.

`@at_least()` establishes a minimum execution duration.

The `Request` parameter is mandatory for endpoints using `@seedgen()`.

### Authentication

This example is located under `private`, so it requires authenticated access.

The following dependency validates the authenticated context:

```python
endpoint_context: EndpointContext = Depends(get_endpoint_context)
```

The dependency obtains the endpoint context associated with the authenticated token.

The context is available to the endpoint when required by its business logic.

### Input parameters

The endpoint receives the requested year through a query parameter:

```python
year: int = Query(default=2000, ge=2000)
```

This defines a default value of 2000 and validates that the year is not earlier than 2000.

Example:

```text
/grand-slam-results?year=2024
```

### Execution flow

The endpoint implementation follows the IVPPR execution model.

| Stage | Responsibility |
|---|---|
| Init | Initializes the execution context. |
| Validate | Validates the request and retrieves the required data. |
| Process | Prepares the processing result. |
| Persist | Performs persistence operations when required. |
| Respond | Builds the final response schema. |

The `request.state` object allows information generated during one execution stage to be made available to subsequent stages.

In this example, the results are stored during validation:

```python
request.state.grand_slams = grand_slams
```

The Process stage then builds a `ProcessResult`:

```python
return ProcessResult(
    persist={},
    respond={
        "year": year,
        "grand_slams": request.state.grand_slams,
    },
)
```

`persist` and `respond` represent separate outputs. This example does not require persistence, so `persist` remains empty.

Finally, Respond constructs the response schema:

```python
return GrandSlamResultsResponse(**result.respond)
```

## 5. Public versus Private endpoints

A public endpoint follows the same structural and execution conventions.

The difference is its location and authentication dependency.

**Private endpoint**

```text
private/
└── service/
    └── grand-slam-results/
        └── get/
            ├── endpoint.py
            └── schemas.py
```

Its implementation includes:

```python
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.dependencies.endpoint_context_dependency import (
    get_endpoint_context,
)
```

And its function signature includes:

```python
endpoint_context: EndpointContext = Depends(get_endpoint_context)
```

**Public endpoint**

```text
public/
└── service/
    └── tournament-calendar/
        └── get/
            ├── endpoint.py
            └── schemas.py
```

For a public endpoint, the authentication dependency and its corresponding imports are omitted.

The `Request` parameter and the seedGen execution conventions remain unchanged.

The access scope is therefore reflected in the directory structure and the endpoint's dependencies.

## 6. Test the endpoint

Start the application and open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

For the private Grand Slam endpoint:

1. Authenticate using the login endpoint.
2. Authorize Swagger with the returned token.
3. Execute the Grand Slam results endpoint.
4. Provide a year, for example `2024`.
5. Verify the response.

Also test:

- A year with no available results, expecting a structured 404 response.
- A year below 2000, expecting request validation to reject it.
- An unauthenticated request, expecting access to be denied.

## Final considerations

A seedGen endpoint is an independent development unit built from its directory structure, implementation and schemas.

The developer defines its responsibilities and business logic. seedGen coordinates its execution, while the API Compiler discovers its location and incorporates it into the application.

Once this pattern is understood, additional endpoints can be built by following the same conventions.

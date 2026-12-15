# API Structure

## 1. Introduction

In seedGen, the directory structure is more than a way to organize source files.

**The directory structure defines the functional distribution of the API.**

The API Compiler interprets this structure, discovers its modules and endpoints, and builds the corresponding API routes automatically.

This approach allows each application to organize its functionality according to its own requirements while following the structural conventions required by seedGen.

## 2. Application modules

All API modules are located under the application's modules directory:

```text
app/
└── modules/
    ├── auth/
    ├── customers/
    ├── products/
    └── orders/
```

Each directory represents a functional module.

Modules can be organized according to the business domains, functional areas or responsibilities of the application.

The names and number of modules are defined by the application developer. seedGen does not impose a predefined business structure.

The compiler discovers the modules automatically.

## 3. Module structure

Within each module, endpoints are organized according to their access scope and functional classification.

A typical structure looks like this:

```text
modules/
└── customers/
    ├── public/
    │   ├── object/
    │   └── service/
    │
    └── private/
        ├── object/
        └── service/
```

### Public and Private

These directories distinguish the access scope of the endpoints.

- **public:** endpoints that do not require authenticated access.
- **private:** endpoints that require authenticated access.

The distinction establishes the intended access policy and allows the application to organize its endpoints accordingly.

Authentication and authorization are handled through the mechanisms provided by seedGen and the application's security configuration.

### Objects and Services

Within each access scope, endpoints can be classified as objects or services.

- **object:** operations associated with application entities or resources, such as customers, products or orders.
- **service:** operations that provide specific functionality or execute business processes.

This classification is a structural and organizational convention. It does not restrict the implementation of business logic.

## 4. Endpoint structure

An endpoint is an atomic development unit.

Each endpoint has its own directory, containing the files required to define its operation.

A typical endpoint structure is:

```text
read/
├── get/
│   ├── endpoint.py
│   └── schemas.py
```

The `endpoint.py` file contains the endpoint implementation, while `schemas.py` defines its input and output schemas when required.

The HTTP method is represented by the corresponding directory (`get`, `post`, etc.).

For example, a customer module could contain:

```text
customers/
└── public/
    └── object/
        └── customer/
            ├── read/
            │   ├── get/
            │   │   ├── endpoint.py
            │   │   └── schemas.py
            │   │
            │   └── _id_customer_/
            │       └── get/
            │           ├── endpoint.py
            │           └── schemas.py
            │
            └── create/
                └── post/
                    ├── endpoint.py
                    └── schemas.py
```

Each endpoint is independent from the others at the structural level. It can be developed, tested and maintained separately, while sharing resources or application components when necessary.

## 5. HTTP methods

The HTTP method is defined by the endpoint's directory and its corresponding FastAPI router decorator.

Common methods include:

| Directory | HTTP method | Typical purpose |
|---|---|---|
| `get` | GET | Retrieve information |
| `post` | POST | Create or execute an operation |
| `put` | PUT | Replace an existing resource |
| `patch` | PATCH | Partially update a resource |
| `delete` | DELETE | Remove a resource |

For example:

```python
ROUTE = EndpointRoute.route(__file__)

router = APIRouter()

@router.get(ROUTE)
async def read_customer(...):
    ...
```

The directory identifies the HTTP method, while `EndpointRoute.route(__file__)` obtains the route from the endpoint's location.

## 6. Route parameters

Route parameters are represented as directories within the endpoint path.

A parameter directory uses the following naming convention:

```text
_parameter_name_
```

The compiler translates this directory into a FastAPI path parameter:

```text
_id_customer_
```

becomes:

```text
{id_customer}
```

For example:

```text
customer/
└── read/
    └── _id_customer_/
        └── get/
            └── endpoint.py
```

Produces the route:

```text
/customers/public/object/customer/read/{id_customer}
```

The endpoint receives the parameter through its function signature:

```python
async def read_customer(
    request: Request,
    id_customer: int,
):
    ...
```

This makes the route structure explicit and keeps the endpoint implementation aligned with its location.

## 7. Query parameters and request data

Not every input parameter is part of the URL path.

Query parameters are declared in the endpoint function using FastAPI parameter definitions.

For example:

```python
async def read_customers(
    request: Request,
    country: str | None = Query(default=None),
    name: str | None = Query(default=None),
):
    ...
```

These parameters are passed through the query string:

```text
/customers/public/object/customer/read?country=Chile&name=John
```

Request bodies are defined through Pydantic schemas and used by the endpoint according to the HTTP operation.

For example, a POST endpoint can receive a request schema:

```python
async def create_customer(
    request: Request,
    customer: CustomerCreateRequest,
):
    ...
```

The distinction is important:

- **Path parameters:** identify a resource or a specific route.
- **Query parameters:** qualify or filter a request.
- **Request body:** carries structured data submitted to an endpoint.

Only path parameters participate in the directory-based route construction.

## 8. Automatic route generation

The endpoint route is obtained through:

```python
ROUTE = EndpointRoute.route(__file__)
```

The method interprets the endpoint's location and generates the corresponding route.

The endpoint implementation then uses this value in its FastAPI router declaration:

```python
router = APIRouter()

@router.get(ROUTE)
async def read_customer(...):
    ...
```

The developer does not need to manually reconstruct the route or register each endpoint in a central router.

The API Compiler discovers the endpoint and incorporates its router into the compiled application.

## 9. Shared resources

Although endpoints are atomic development units, they can share resources.

A module can define a dedicated resource directory:

```text
customers/
├── _resources/
│   ├── customers.py
│   └── customer_types.py
│
├── public/
└── private/
```

Resources can contain data, constants or reusable components required by multiple endpoints.

This avoids unnecessary duplication while preserving the independence of endpoint implementations.

## 10. Flexible functional organization

seedGen establishes structural conventions, not a mandatory business distribution.

An application can organize its modules and resources according to its own functional requirements.

For example:

```text
modules/
├── sales/
│   ├── public/
│   └── private/
│
├── inventory/
│   ├── public/
│   └── private/
│
└── reporting/
    ├── public/
    └── private/
```

Another application may use a completely different module distribution.

As long as the required structural conventions are respected, the compiler can discover and process the endpoints.

## 11. Summary

The seedGen API structure follows a few fundamental principles:

- Modules organize the functional areas of the application.
- Public and Private define the intended access scope.
- Objects and Services classify endpoint responsibilities.
- HTTP methods are represented by endpoint directories.
- Path parameters are represented through parameter directories.
- Query parameters and request bodies are declared in the endpoint implementation.
- Each endpoint is an atomic development unit.
- Endpoint routes are generated automatically from their directory structure.
- Shared resources can be used without compromising endpoint independence.

**The result is an API whose structure describes its distribution, whose endpoints are independently manageable, and whose routes are assembled automatically by the API Compiler.**

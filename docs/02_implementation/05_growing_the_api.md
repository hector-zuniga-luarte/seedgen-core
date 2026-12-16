# Growing the API

Once the initial API is running, extending it should follow the same conventions used to build the first endpoint.

The goal is to incorporate new functionality without introducing unnecessary complexity or requiring changes to a central endpoint registry.

## 1. Adding modules

Modules represent the functional areas of the API.

To introduce a new module:

1. Create its directory under `app/modules`.
2. Define its functional organization.
3. Add the required access scopes (`public` or `private`).
4. Organize its endpoints according to their nature (`object` or `service`).

The API compiler discovers modules from the application structure. No manual module registration is required.

## 2. Adding endpoints

Each endpoint is an independent implementation unit.

To add one:

1. Create its directory following the endpoint structure.
2. Select the appropriate HTTP method.
3. Define its input and output schemas.
4. Implement the endpoint using the SeedGen execution model.
5. Include the required router and route declaration.

The compiler discovers the endpoint and incorporates it into the API.

This approach allows endpoints to be added incrementally, without modifying existing endpoint implementations.

## 3. Organizing shared resources

Resources that are shared by multiple endpoints should be placed in the appropriate `_resources` directory.

For example, a module may contain common data, queries, validation logic or other reusable components.

The objective is to avoid unnecessary duplication while keeping endpoint implementations focused on their own responsibilities.

Shared application-level functionality should remain outside individual endpoint directories and be organized according to its scope of use.

## 4. Implementing authentication

Access control is defined through the API structure.

- `public`: endpoints available without authentication.
- `private`: endpoints that require an authenticated request.

Private endpoints use the SeedGen endpoint context dependency to access the authenticated execution context.

The application must also initialize the token blacklist and expose it through `api.state`, as described in the application setup.

Authentication should be introduced according to the actual access requirements of each endpoint, rather than added indiscriminately to the entire API.

## 5. Endpoint Seeds

An Endpoint Seed is a design specification for an endpoint, defined before its implementation begins.

It describes the endpoint's expected behavior and establishes the information needed to implement and integrate it independently.

An Endpoint Seed should define, at minimum:

- **Purpose:** what the endpoint is expected to accomplish.
- **Route:** its location within the API.
- **HTTP method:** the operation it exposes.
- **Access scope:** public or private.
- **Input contract:** path parameters, query parameters and request body.
- **Output contract:** response schema and expected result.
- **Dependencies:** resources, services or other components required.
- **Expected errors:** relevant validation and business error conditions.

The Endpoint Seed acts as a common reference between design, implementation and testing.

### Endpoint Seeds as work units

Because an endpoint has a defined structure, contract and responsibility, it can be treated as an independent work unit.

This makes it possible to:

- Define endpoint requirements before development begins.
- Assign different endpoints to different developers.
- Implement endpoints in parallel.
- Review implementations against an agreed contract.
- Integrate completed endpoints through the API compiler.

The module structure provides the organizational context, while the Endpoint Seed provides the implementation specification.

## 6. Growing incrementally

SeedGen is designed to support incremental API development.

New modules and endpoints can be incorporated as the application evolves, following the same conventions and execution model.

The compiler takes care of discovering and integrating the resulting structure.

The development process therefore remains focused on defining responsibilities, implementing endpoint behavior and maintaining clear contracts.

**The objective is not to build a larger API faster, but to build an API that remains understandable, manageable and consistent as it grows.**
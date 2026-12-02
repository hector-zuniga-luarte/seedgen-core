# Token Factory

## Overview

The Token Factory is the seedGen Core component responsible for generating authentication tokens.

It provides a standardized mechanism for creating tokens while allowing each API application to determine the identity of the requesting subject and the type of token required.

The Token Factory does not authenticate users, validate credentials, or determine application-specific access policies.

Those responsibilities belong to the API application.

The application provides the information required by the factory, including the identity to be represented by the token and the token type to be generated.

This separation allows seedGen to provide a reusable token-generation mechanism without imposing a specific authentication model on the consuming application.

## Separation of Responsibilities

Token generation involves two distinct responsibilities:

**API Application**

The API application is responsible for:

- Authenticating the requesting subject.
- Validating the credentials or authentication mechanism.
- Determining the identity associated with the request.
- Determining the type of token required.
- Providing the corresponding information to the Token Factory.

**Token Factory**

The Token Factory is responsible for:

- Receiving the identity and token type.
- Constructing the token payload.
- Applying the configured signing algorithm and secret.
- Generating the signed token.
- Returning the resulting token to the application.

The factory does not decide whether a subject is allowed to authenticate. It generates a token based on the information supplied by the application.

## Identity

The identity represents the subject for whom the token is being generated.

The API application determines this identity after completing its authentication process.

The identity data must contain the information required by the application to identify the subject during subsequent endpoint executions.

For example, an application may represent an authenticated user through a structured identity object containing:

```python
identity = {
    "id_app_user": 125,
    "email": "john.smith@example.com",
    "id_entity": 42,
    "id_app_profile": 3,
}
```

The actual identity structure is application-dependent.

seedGen does not impose a universal user model or require a specific set of identity attributes. The consuming application defines the information that must be represented in the token.

The important distinction is that the identity is determined by the application, not inferred or authenticated by the Token Factory.

## Token Type

The token type determines the kind of token that the application requests the factory to generate.

This value is supplied by the API application according to its authentication and authorization model.

Different applications may require different token types depending on their architecture and use cases.

For example, an application may distinguish between tokens issued to authenticated users and tokens issued for other application-defined purposes.

The Token Factory receives this classification and generates the corresponding token according to the supported configuration and payload rules.

The factory does not independently determine the intended consumer or authentication scenario.

**The API application defines the meaning and use of each token type.**

## Token Generation

The Token Factory receives the information required to generate the token.

Conceptually, the operation follows this sequence:

```text
              API Application
                     |
                     |
          Authenticate the subject
                     |
                     v
          Determine the identity
                     |
                     v
          Determine the token type
                     |
                     v
              Token Factory
                     |
                     v
             Build token payload
                     |
                     v
              Sign the token
                     |
                     v
             Generated token
                     |
                     v
              API Application
```

The application supplies the identity and token type. The factory handles the token-generation mechanism.

This establishes a clear separation between authentication decisions and token construction.

## Token Payload

The generated token contains the information required by seedGen and the consuming application.

The payload includes the application-provided identity and the token-related information required for token validation and execution context reconstruction.

Depending on the implementation, this includes standard JWT claims such as:

| Claim | Purpose |
|---|---|
| `iat` | Token issuance time. |
| `exp` | Token expiration time. |
| `jti` | Unique token identifier. |

The application identity is represented in the token payload according to the structure defined by the consuming application.

The token is signed using the configured algorithm and signing secret.

The signing configuration belongs to the API application's deployment configuration.

## Token Security

The Token Factory uses signed tokens to ensure that the token payload can be verified by the application.

The signing algorithm and secret are configured by the consuming application.

The secret must be treated as sensitive configuration and must never be exposed through API responses, logs, or client-side application code.

The Token Factory is responsible for applying the configured signing mechanism. The API application remains responsible for validating authentication credentials before requesting token generation and for enforcing authorization during subsequent requests.

A valid signature establishes token integrity. It does not, by itself, establish that the represented subject is authorized to perform a particular operation.

## Integration with Endpoint Execution

Tokens generated by the Token Factory are consumed by the seedGen endpoint execution mechanism.

During an authenticated request, the application validates the token and provides the resulting endpoint context to seedGen.

The execution context can then expose the identity and other contextual information required by the endpoint.

This creates a clear relationship between token generation and endpoint execution:

```text
       Authentication
              |
              v
       Token Factory
              |
              v
        Signed Token
              |
              v
       HTTP Request
              |
              v
       Token Validation
              |
              v
       Endpoint Context
              |
              v
      Endpoint Execution
```

The Token Factory is responsible for token creation. Token validation and the interpretation of the resulting identity belong to the consuming application's authentication integration.

## Design Principles

The Token Factory follows these principles:

**Application-defined identity**

The consuming application determines the identity represented by the token. seedGen does not impose a user or identity model.

**Application-defined token type**

The consuming application determines which token type is required. The factory receives this information and applies the corresponding generation mechanism.

**Separation of authentication and generation**

Authentication and credential validation belong to the application. Token construction and signing belong to the factory.

**Centralized token generation**

Token creation follows a common mechanism, reducing the need for each application endpoint to implement its own token-generation logic.

**Security through configuration**

Signing algorithms and secrets are supplied through the application's configuration rather than embedded in endpoint business logic.

## Conclusion

The Token Factory provides a reusable token-generation mechanism within seedGen Core.

Its flexibility comes from a deliberate separation of responsibilities: the consuming application determines who is requesting the token and which type of token is required, while the factory handles its construction and signing.

This allows different API applications to use the same token-generation mechanism while retaining control over their own authentication models, identity structures, and token policies.
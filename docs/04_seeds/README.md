# Seeds

## Overview

Seeds are domain-specific example catalogs built following the seedGen application organization standard.

They provide structured, functional examples of how API applications can be organized and implemented for different domains and purposes.

A Seed is not a standalone application or an independent application architecture. It is a directory structure that follows the conventions established by seedGen and can be incorporated into a seedGen API application.

## Relationship with the Base Application

All Seeds share the same application foundation: **seedgen-api-base**.

The base application provides the common structure, configuration, and technical mechanisms required to build and run a seedGen API.

It also includes its own `Examples` catalog, which demonstrates the fundamental endpoint types and implementation conventions supported by seedGen.

Seeds extend this foundation with additional catalogs focused on specific domains.

This separation establishes a consistent model:

- **seedgen-core:** provides the mechanisms for building and executing FastAPI REST APIs.
- **seedgen-api-base:** provides the common application structure and technical foundation.
- **Seeds:** provide domain-specific example catalogs organized according to the seedGen standard.

## Using a Seed

A Seed is distributed as a ZIP archive containing its module directory structure.

To incorporate a Seed into an existing `seedgen-api-base` application:

1. Download the desired Seed ZIP archive.
2. Extract its contents directly into the application's `app/modules/` directory.
3. The extraction creates a new module directory alongside the existing modules.

For example, extracting `01_seed_paes.zip` creates the following structure:

```text
app/
└── modules/
    ├── auth/
    ├── examples/
    └── paes/
        ├── _resources/
        └── resultados/
            └── ...
```

No changes to the base application structure are required. The new module follows the same organization conventions and can be discovered and compiled by seedGen.

## Seed Organization

A Seed follows the directory and organizational conventions expected by seedGen applications.

Its structure can include:

- Modules and endpoints.
- Business objects and data models.
- Shared resources and services.
- Example data and domain-specific functionality.

The contents depend on the purpose and domain of each catalog.

The objective is to provide coherent, functional examples that can be understood, explored, and extended.

## Available Seeds

### PAES — University Admission

The first Seed example provides a simple API endpoint for retrieving an example of PAES admission scores.

It demonstrates how a new domain-specific module can be added to an existing application using the standard seedGen directory structure.

**Archive:** `01_seed_paes.zip`

This first example can be used as a starting point for creating additional Seeds.

By following its organization and the endpoint implementation examples provided by the base application's `Examples` catalog, new domain-specific catalogs can be developed and incorporated using the same conventions.

## Growing the Seed Catalog

The seedGen Seeds collection is intended to grow over time, covering different domains and application scenarios.

Each Seed represents a concrete possibility for building an API on top of the same application foundation.

New catalogs can be introduced without changing the fundamental architecture or development conventions shared by seedGen applications.

---

**One foundation. One standard. Many possibilities.**
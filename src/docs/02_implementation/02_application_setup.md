# Application Setup

This document explains how to configure a FastAPI application to work with `seedgen-core`.

The application entry point is `main.py`. It is responsible for loading configuration, compiling the API structure, creating the FastAPI application, registering routers and initializing the core services.

## 1. Project configuration

The application uses a `.env` file located in the project root directory.

The project root is resolved relative to `main.py`:

```python
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")
```

Loading the environment variables before importing the application settings ensures that the configuration is available when the settings object is initialized.

### Environment variables

The `.env` file contains the configuration parameters used by both the application and seedGen.

Example:

```ini
# ============================================================
# Core settings
# ============================================================

SEEDGEN_TIMEZONE=America/Santiago

SEEDGEN_DATE_FORMAT=%d.%m.%Y
SEEDGEN_DATETIME_FORMAT=%d.%m.%Y %H:%M
SEEDGEN_DATETIME_SECONDS_FORMAT=%d.%m.%Y %H:%M:%S
SEEDGEN_DATETIME_MICROSECONDS_FORMAT=%d.%m.%Y %H:%M:%S.%f

# ============================================================
# Token factory settings
# ============================================================

SEEDGEN_TOKEN_SECRET_KEY=YOUR_OWN_SECRET_KEY
SEEDGEN_TOKEN_ALGORITHM=HS256
SEEDGEN_TOKEN_EXPIRES_MINUTES=60

# ============================================================
# Application settings
# ============================================================

APP_NAME=seedGen API Base
APP_VERSION=0.1.0

# ============================================================
# Server settings
# ============================================================

APP_HOST=localhost
APP_PORT=8000
APP_RELOAD=true

# ============================================================
# Environment
# ============================================================

APP_CURRENT_ENV=DEV
```

The parameters can be modified according to the requirements of each application.

**Important:** Always generate your own secret key for JWT signing. Never publish or commit real secrets to source control. The `.env` file should be excluded from version control.

## 2. Application settings

Application configuration is centralized in:

```text
app/
└── core/
    └── configuration/
        └── settings.py
```

The application imports its configuration through the `settings` object:

```python
from app.core.configuration.settings import settings
```

This provides a centralized configuration interface for accessing environment variables throughout the application.

For example:

```python
settings.APP_NAME
settings.APP_VERSION
settings.APP_HOST
settings.APP_PORT
settings.APP_CURRENT_ENV
```

## 3. Application paths

The application modules are located under `app/modules`.

```python
APP_DIR = PROJECT_ROOT / "app"
MODULES_DIR = APP_DIR / "modules"
```

`MODULES_DIR` is the root directory passed to the seedGen API Compiler.

## 4. API compilation

The API Compiler discovers and processes the application modules and their endpoints.

```python
compiled_api = SeedGenAPICompiler.compile(
    application_root=MODULES_DIR,
)
```

The compilation process produces a `SeedGenCompiledAPI` instance containing the discovered API catalog and the routers ready to be registered.

The compiler is responsible for interpreting the application structure. Routers do not need to be registered individually by the application.

### OpenAPI catalog

The compiled catalog can be used to generate the OpenAPI tags:

```python
openapi_tags = [
    module.to_openapi_tag()
    for module in compiled_api.catalog.modules
]
```

These tags allow Swagger UI to organize endpoints according to their corresponding modules.

## 5. FastAPI application

Create the FastAPI application using the centralized settings and the OpenAPI catalog:

```python
api = FastAPI(
    title=settings.APP_NAME,
    description="API base based on seedGen core.",
    version=settings.APP_VERSION,
    openapi_tags=openapi_tags,
    swagger_ui_parameters={
        "tagsSorter": "alpha",
    },
)
```

## 6. Initialize application state

Some seedGen components require shared application-level objects.

These objects are registered through `api.state`.

### Logging

Initialize the seedGen logger:

```python
logger = SeedGenLogger(
    log_path=Path("logs"),
)

api.state.seedgen_logger = logger
```

### Application environment

Register the current application environment:

```python
api.state.seedgen_environment = settings.APP_CURRENT_ENV
```

### Token blacklist

Initialize the token storage and blacklist:

```python
token_storage = SeedGenMemoryTokenStorage()

token_blacklist = SeedGenTokenBlacklist(
    storage=token_storage,
)

api.state.token_blacklist = token_blacklist
```

These initializations must be performed when the corresponding seedGen mechanisms are used.

## 7. Register compiled routers

Once the FastAPI application has been created, register the routers generated by the compiler:

```python
compiled_api.mount(api)
```

This makes the discovered endpoints available through the FastAPI application.

The compiler handles router registration according to the compiled API structure.

## 8. Register exception handling

Register the seedGen exception handler:

```python
api.add_exception_handler(
    SeedGenError,
    seedgen_error_handler,
)
```

This allows the application to handle `SeedGenError` exceptions using the standard seedGen error response mechanism.

## 9. Run the application

The application can be started directly through its entry point:

```python
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:api",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_RELOAD,
    )
```

Run the application from the project root:

```cmd
python -m app.main
```

The application will start using the configuration defined in `.env`.

## Application initialization summary

The `main.py` entry point coordinates the following operations:

1. Load environment variables.
2. Import application settings and seedGen components.
3. Define application paths.
4. Compile the API structure.
5. Generate OpenAPI tags from the compiled catalog.
6. Create the FastAPI application.
7. Initialize the required objects in `api.state`.
8. Mount the compiled routers.
9. Register the seedGen exception handler.
10. Start the application through Uvicorn.

The result is a FastAPI application configured to use the capabilities provided by `seedgen-core`.

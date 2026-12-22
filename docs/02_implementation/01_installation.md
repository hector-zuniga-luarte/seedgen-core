# Installation

## Prerequisites

Before installing `seedgen-core`, make sure you have:

- Python 3.13.
- pip package installer.

## Prepare the environment

Download the [seedgen-api-base application](https://github.com/hector-zuniga-luarte/seedgen-core/blob/main/docs/03_base/seedgen-api-base.zip) and extract it to your preferred working directory.

Open a terminal in the root directory of the `seedgen-api-base` project.

Create a virtual environment:

```cmd
py -3.13 -m venv .venv
```

Activate the virtual environment:

```cmd
.venv\Scripts\activate
```

Upgrade pip:

```cmd
python -m pip install --upgrade pip
```

Verify the Python installation:

```cmd
python --version
python -m pip --version
```

## Install dependencies

Install the application dependencies listed in `requirements.txt`:

```cmd
python -m pip install -r requirements.txt
```

This installs `seedgen-core` and all required dependencies into the active virtual environment.

## Verify installation

List the installed packages:

```cmd
python -m pip list
```

Verify that `seedgen-core` appears in the package list along with its dependencies.

During local development, `seedgen-core` may be installed in editable mode, pointing to its local source directory.

## Application configuration

The `.env` file contains the application configuration parameters.

Review and modify these values according to your environment and project requirements before starting the application.

## Run the base seedGen API

Start the application:

```cmd
python -m app.main
```

During startup, the seedGen API Compiler analyzes the application structure, discovers the available modules and endpoints, and loads their corresponding routers.

A successful compilation should report:

- All expected modules and endpoints discovered.
- All endpoints successfully loaded.
- No rejected endpoints or compilation errors.
- No diagnostic messages.

For example:

```text
============================================================
 seedGen API Compiler
============================================================

 Application
 └─ C:\software\projects\seedgen\seedgen-api-base\app\modules

 Catalog
 ├─ Modules found   : 2
 └─ Endpoints found : 6

 Modules
 ├─ auth
    └─ [LOAD] POST /auth/login

 └─ examples
    ├─ [LOAD] GET /examples/tennis-api/private/service/grand-slam-results/{year}
    ├─ [LOAD] GET /examples/tennis-api/private/service/technical-error-simulation
    ├─ [LOAD] GET /examples/tennis-api/public/object/player/read/{id_player}
    ├─ [LOAD] GET /examples/tennis-api/public/object/player/read
    └─ [LOAD] POST /examples/tennis-api/public/service/register-player

============================================================
 Compilation completed
============================================================

 Endpoints   : 6
 Loaded      : 6
 Rejected    : 0
 Errors      : 0
 Routers     : 6
 Diagnostics : 0

============================================================
INFO:     Started server process [12040]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## Verify the API

Open the Swagger UI in your browser:

```text
http://127.0.0.1:8000/docs
```

Verify that:

- The expected modules and endpoints are listed.
- Endpoint definitions and request/response schemas are displayed correctly.
- Public endpoints can be executed successfully.
- Authenticated endpoints can be accessed using a valid authentication token.

The installation is complete when the application starts successfully, the compiler loads all expected endpoints, and the API operations work as documented.

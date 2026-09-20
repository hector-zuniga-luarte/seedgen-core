# seedGen — API Compiler: catálogo, validación y carga de routers

## Estado

**Etapa completada y validada.**

El compilador de seedGen ya constituye una pieza funcional: recibe un `application_root`, interpreta la estructura de carpetas como gramática de API, construye un catálogo semántico, valida la estructura, intenta cargar los endpoints válidos y entrega un `SeedGenCompiledAPI` que puede ser montado directamente sobre FastAPI.

La prueba realizada sobre el proyecto real encontró **33 endpoints**, **8 módulos**, rechazó **0 endpoints por errores de gramática** y logró cargar correctamente el endpoint de prueba. Los restantes errores corresponden a dependencias de infraestructura ausentes (`sqlalchemy`, `app`, `PIL`, `psutil`), no a errores del compilador.

---

## Pipeline implementado

```text
application_root
       │
       ▼
SeedGenCatalogBuilder
       │
       ▼
ApiCatalog
       │
       ▼
SeedGenCatalogValidator
       │
       ▼
diagnostics
       │
       ▼
SeedGenRouterLoader
       │
       ├── routers
       └── load_errors
       │
       ▼
SeedGenCompiledAPI
       │
       ▼
compiled_api.mount(api)
       │
       ▼
FastAPI
```

El compilador mantiene separadas las responsabilidades:

* **CatalogBuilder:** descubre e interpreta la estructura.
* **CatalogValidator:** valida la gramática.
* **RouterLoader:** importa los endpoints que superaron la validación.
* **CompiledAPI:** representa el resultado semántico de la compilación.
* **Compiler:** coordina el proceso y presenta el resultado final.

---

## `application_root` como límite de compilación

`application_root` representa el **ámbito del filesystem que seedGen debe interpretar**.

El compilador no asume que existe una carpeta `modules`. Puede compilar cualquier raíz válida:

```python
compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules/test_endpoint"),
)
```

La raíz se normaliza mediante:

```python
application_root = application_root.resolve()
```

Esto es necesario porque todas las operaciones relativas de descubrimiento y construcción de rutas deben utilizar el mismo límite absoluto.

---

## Contexto de compilación

Se utiliza un `ContextVar` específico para exponer temporalmente `application_root` durante la compilación:

```python
SeedGenCompilationContext
```

Este contexto es independiente del `ExecutionContext` utilizado durante la ejecución de endpoints.

La decisión importante es que **el application root pertenece conceptualmente a la compilación, no a la ejecución**.

El compilador establece el contexto antes de iniciar el proceso y siempre lo restaura mediante el token correspondiente.

---

## CatalogBuilder

`SeedGenCatalogBuilder` convierte la estructura física de carpetas en un `ApiCatalog`.

La estructura de carpetas constituye la **gramática de endpoints de seedGen**.

El builder:

1. Descubre todos los `endpoint.py` bajo `application_root`.
2. Obtiene el método HTTP desde la carpeta inmediatamente superior.
3. Obtiene el módulo desde el primer nivel de la raíz de compilación.
4. Construye el Python import path.
5. Utiliza `EndpointRoute.from_file()` para interpretar la estructura de recursos.
6. Construye los `ApiEndpoint`.
7. Carga los metadatos de los módulos.

Punto importante:

```python
route=route_info.route
module_route=route_info.prefix_route
```

`route` es relativo al módulo.

`module_route` representa el prefijo del módulo.

Por ejemplo:

```text
usuarios/
    get/
        endpoint.py
```

produce:

```text
module       = usuarios
module_route = /usuarios
route        = /
```

La ruta pública resultante es:

```text
/usuarios
```

---

## Validación

El validador comprueba la gramática de seedGen antes de importar los endpoints.

Actualmente valida:

* método HTTP válido;
* sintaxis `_param_` para parámetros de ruta;
* duplicidad lógica de endpoints.

La clave de duplicidad es:

```python
(
    endpoint.module,
    endpoint.method,
    endpoint.route,
)
```

Esto es correcto porque `route` es relativo al módulo.

La estructura de carpetas ya hace que los endpoints duplicados sean muy difíciles de producir, pero mantener esta validación es útil porque también protege al compilador frente a errores de interpretación de su propia gramática.

De hecho, esta validación permitió descubrir un error real del compilador: inicialmente se estaba tratando `route` como identificador global cuando debía interpretarse dentro del módulo.

---

## Separación entre diagnóstico y error de carga

Se estableció una distinción fundamental:

### Grammar diagnostic

El endpoint tiene un problema estructural y no debe ser cargado.

Representado por:

```python
GrammarDiagnostic
```

Resultado:

```text
[REJECT]
```

### Load error

El endpoint tiene una estructura válida, pero falló al importarse.

Representado por:

```python
SeedGenLoadError
```

Resultado:

```text
[ERROR]
```

Esto permite que una dependencia ausente como:

```text
ModuleNotFoundError: No module named 'sqlalchemy'
```

no sea confundida con un error de la gramática de seedGen.

---

## Router Loader

`SeedGenRouterLoader` carga cada endpoint de forma independiente.

Un endpoint que falla no aborta la compilación completa.

Los errores se acumulan en:

```python
load_errors
```

y el loader no imprime nada.

La consola pertenece exclusivamente al compilador.

Esto mantiene la separación:

```text
componentes internos → producen información

compiler → presenta el resultado
```

---

## `SeedGenCompiledRouter`

Se descartó la idea inicial de trabajar simplemente con:

```python
list[APIRouter]
```

porque el compilador necesitaba conservar también el prefijo semántico asociado al router.

Se creó:

```python
@dataclass(slots=True)
class SeedGenCompiledRouter:

    router: APIRouter
    prefix: str
```

De esta forma:

```python
compiled_api.mount(api)
```

puede hacer directamente:

```python
api.include_router(
    compiled_router.router,
    prefix=compiled_router.prefix,
)
```

Esto conserva el comportamiento original de seedGen y evita reconstruir manualmente las rutas FastAPI.

También evita manipular innecesariamente los parámetros internos de `APIRoute`.

---

## Ruta raíz del endpoint

La gramática de seedGen mantiene:

```python
ROUTE = "/"
```

para un endpoint ubicado directamente en el módulo.

Durante la composición del router se normaliza internamente el `/` para permitir que:

```text
module prefix + endpoint route
```

produzca la ruta pública esperada.

No se modificó `EndpointRoute` para solucionar este comportamiento.

La gramática y la composición permanecen conceptualmente separadas.

---

## Resultado compilado

`SeedGenCompiledAPI` es ahora el resultado semántico definitivo de la compilación.

Contiene:

```text
application_root
routers
catalog
diagnostics
load_errors
```

Esto permite inspeccionar el resultado antes de montarlo en FastAPI.

El cliente puede hacer:

```python
compiled_api = SeedGenAPICompiler.compile(
    application_root=Path("modules/test_endpoint"),
)

compiled_api.mount(api)
```

El compilador deja de ser simplemente una función que "busca routers" y pasa a producir una **representación compilada de la API**.

---

## Renderer

Se construyó `ApiCatalogJsonRenderer` para representar el resultado del compilador como JSON.

El objeto resultante expone, entre otros:

* application root;
* endpoints descubiertos;
* módulo;
* método;
* ruta;
* parámetros;
* filesystem path;
* routers cargados;
* rutas efectivas;
* diagnostics.

Este objeto se considera una pieza especialmente valiosa porque permite observar el resultado de la compilación de forma independiente de FastAPI.

---

## Resultado de la prueba real

Sobre el árbol real:

```text
33 endpoints
8 módulos
```

Resultado final:

```text
Endpoints   : 33
Loaded      : 1
Rejected    : 0
Errors      : 32
Routers     : 1
Diagnostics : 0
```

El único endpoint cargado correctamente fue el endpoint de prueba, mientras que los restantes fallaron debido a dependencias externas no disponibles en el entorno de prueba.

Esto constituye una prueba importante:

**el compilador ya distingue correctamente entre estructura válida y capacidad de carga del entorno.**

---

# Próxima etapa: reimplementación de IVPPR

La siguiente etapa será reimplementar IVPPR sobre esta infraestructura.

Objetivo inmediato:

```text
endpoint seedGen
      ↓
IVPPR
      ↓
sin infraestructura
sin BD
sin dependencias externas
      ↓
endpoint funcional válido
```

Esto permitirá probar el compilador en condiciones mucho más controladas.

La prueba importante ya no será solamente:

> "¿El compilador encuentra y carga un endpoint?"

sino:

> **"¿El compilador puede producir una API funcional a partir de un endpoint seedGen completo, cuya lógica de negocio sea ejecutada mediante IVPPR?"**

La intención es construir primero endpoints funcionales que no requieran infraestructura ni base de datos.

Si esos endpoints pueden:

1. ser descubiertos;
2. ser validados;
3. ser cargados;
4. ejecutar IVPPR;
5. producir una respuesta válida;
6. montarse directamente sobre FastAPI;

entonces se tendrá una prueba mucho más fuerte de que **seedGen realmente está funcionando como API Factory**.

---

## Conclusión

Esta etapa deja establecida una frontera clara:

```text
filesystem
    ↓
gramática seedGen
    ↓
catálogo semántico
    ↓
validación
    ↓
carga
    ↓
API compilada
    ↓
FastAPI
```

El compilador ya no es solamente infraestructura auxiliar.

**Ya compila.**

# Contrato: notificaciones

Lo que comparten las tareas. Ningún brief lo cambia por su cuenta: si hay que cambiarlo, se para y
se decide aquí.

## Mapa

| Brief | Zona (archivos) | Depende de | En paralelo con |
|---|---|---|---|
| [notificaciones-1](notificaciones-1.md) | App, modelos, admin, migración, `notificar`, correo en `settings/base.py`, `notificaciones/tests.py` | nada | notificaciones-2 |
| [notificaciones-2](notificaciones-2.md) | Serializers, vistas, `notificaciones/urls.py`, include en `template_django_standalone/urls.py`, `notificaciones/pruebas_api.py` | nada | notificaciones-1 |

- Van en paralelo: no hay archivo en las dos zonas, y este contrato ya fija modelos, `notificar`, rutas y respuestas.
- `notificaciones/tests.py` es del brief 1. Al final carga `notificaciones.pruebas_api` si ese módulo existe, así el comando de la spec recoge las dos zonas al integrar. En el worktree del brief 1, sin el otro módulo, solo corren sus pruebas.
- `pruebas_api.py` no entra en `python_files` de pytest (`test_*.py`, `*_test.py`, `tests.py`). No se recolecta dos veces.

## Datos y nombres

App `notificaciones`. Config `notificaciones.apps.NotificacionesConfig`, `name = "notificaciones"`, `default_auto_field = "django.db.models.BigAutoField"`, sin `ready()`. En `INSTALLED_APPS`, un `append` de `"notificaciones.apps.NotificacionesConfig"` inmediatamente después del de `production`, fuera del `if USE_DRF`.

Sin `Timestampable`, sin `SoftDeletes`, sin `db_table`, sin permisos custom en `Meta`. El `post_migrate` de `users` reparte los codenames de Django; no se toca.

| Modelo | Campos | Meta y relaciones |
|---|---|---|
| `Grupo` | `nombre`: `CharField(max_length=150, unique=True)` | `ordering = ["nombre"]`. `__str__` devuelve `nombre`. |
| `Plantilla` | `nombre`: `CharField(max_length=150, unique=True)`. `asunto`: `CharField(max_length=255)`. `cuerpo`: `TextField()` | `ordering = ["nombre"]`. `__str__` devuelve `nombre`. Solo admin. |
| `Destinatario` | `nombre`: `CharField(max_length=150)`. `correo`: `EmailField()` (no único). `activo`: `BooleanField(default=True)`. `grupos`: `ManyToManyField(Grupo, blank=True, related_name="destinatarios")` | `ordering = ["id"]`. `__str__` devuelve `f"{nombre} <{correo}>"`. |
| `Envio` | `grupo`: `ForeignKey(Grupo, on_delete=PROTECT, related_name="envios")`. `plantilla`: igual con `Plantilla`. `destinatario`: igual con `Destinatario`. `correo`: `EmailField()`. `resultado`: `CharField(max_length=10, choices=Resultado.choices)` con `Resultado.ENVIADO = "enviado"` y `Resultado.FALLIDO = "fallido"`. `error`: `TextField(blank=True, default="")`. `momento`: `DateTimeField(auto_now_add=True)` | `ordering = ["id"]`. `__str__` devuelve `f"{correo} ({resultado})"`. |

`__str__` no usa `get_full_name`. No hay campo de canal. `correo` puede repetirse entre destinatarios.

Auditlog, en `notificaciones/models.py`, sin `mask_fields`:

```python
auditlog.register(Destinatario, m2m_fields=["grupos"])
auditlog.register(Grupo)
auditlog.register(Plantilla)
```

`Envio` no se registra.

Correo, en `settings/base.py`, después de `DEFAULT_AUTO_FIELD`. No se lee de entorno y no se pisa en `local.py`, `development.py` ni `production.py`:

```python
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
DEFAULT_FROM_EMAIL = "notificaciones@localhost"
```

### `notificar(grupo, plantilla, contexto)`

Módulo `notificaciones.notificar`. Excepción `NotificacionError(Exception)`. Import de envío: `from django.core.mail import send_mail`.

`grupo` y `plantilla` son el `nombre` único (string, sin strip). `contexto` es un `dict` para todos los destinatarios. Orden, y se corta en el primer fallo de esta lista sin enviar y sin filas:

1. `Grupo.objects.get(nombre=grupo)`. Si no está: `NotificacionError("grupo no existe")`.
2. `Plantilla.objects.get(nombre=plantilla)`. Si no está: `NotificacionError("plantilla no existe")`.
3. Si `contexto` no es `dict`: `NotificacionError("contexto invalido")`.
4. `asunto = plantilla.asunto.format(**contexto)` y lo mismo con `cuerpo`. Una clave que el texto no usa se ignora. `KeyError`, `ValueError` o `IndexError`: `NotificacionError("plantilla no se puede formatear")`.

Después, destinatarios `grupo.destinatarios.filter(activo=True).order_by("id")`. Si no hay ninguno: `{"enviados": [], "fallidos": []}`, sin excepción y sin filas.

Cada activo es un intento, en ese orden, con el mismo asunto y el mismo cuerpo. Un inactivo no se intenta y no sale en el retorno. No hay una transacción que borre las filas ya guardadas si un intento posterior falla.

- Éxito: `send_mail(asunto, cuerpo, settings.DEFAULT_FROM_EMAIL, [destinatario.correo], fail_silently=False)`. Fila `resultado="enviado"`, `error=""`. El correo se agrega a `enviados`.
- Cualquier `Exception`: se sigue con el resto. Fila `resultado="fallido"`, `error=str(exc)`. Se agrega `{"correo": destinatario.correo, "error": str(exc)}` a `fallidos`. No se relanza, aunque fallen todos.

La fila guarda el grupo, la plantilla, el destinatario y la copia de `correo`. `momento` lo pone el campo. Retorno:

```json
{"enviados": ["ana@enorchile.cl"], "fallidos": [{"correo": "ben@enorchile.cl", "error": "texto"}]}
```

### Cierre de `notificaciones/tests.py`

El brief 1 deja este bloque al final del módulo, tal cual. Solo copia clases y funciones definidas en ese módulo (no un `TestCase` importado):

```python
def _cargar_pruebas(modulo: str) -> None:
    try:
        importado = importlib.import_module(modulo)
    except ModuleNotFoundError:
        return
    for nombre, valor in vars(importado).items():
        if getattr(valor, "__module__", None) != modulo:
            continue
        if nombre.startswith("Test") or nombre.startswith("test_"):
            globals()[nombre] = valor


_cargar_pruebas("notificaciones.pruebas_api")
```

Clases del brief 1: prefijo `TestModelo` o `TestEnvio`. Clases del brief 2: prefijo `TestApi`, definidas en `pruebas_api.py`.

## Endpoints / interfaces

Include en `template_django_standalone/urls.py`, dentro del `if settings.USE_DRF` que ya existe, junto al de `users`:

```python
path("api/v1/", include("notificaciones.urls"))
```

Rutas en `notificaciones/urls.py` (sin el prefijo `api/v1/`, con barra final):

| Método y ruta | Auth y permisos | Forma de la respuesta | Notas |
|---|---|---|---|
| `GET /api/v1/notificaciones/destinatarios/` | `IsAuthenticated` + `DjangoModelPermissions` (`view_destinatario`) | 200, página: `count`, `next`, `previous`, `results` | `PAGE_SIZE` 20, el de `REST_FRAMEWORK`. `filter_backends = []`. |
| `POST /api/v1/notificaciones/destinatarios/` | `add_destinatario` | 201, un objeto | |
| `GET /api/v1/notificaciones/destinatarios/<int:pk>/` | `view_destinatario` | 200, un objeto | pk inexistente: 404 |
| `PUT /api/v1/notificaciones/destinatarios/<int:pk>/` | `change_destinatario` | 200, un objeto | Campos obligatorios, `grupos` incluido. |
| `PATCH /api/v1/notificaciones/destinatarios/<int:pk>/` | `change_destinatario` | 200, un objeto | Sin la clave `grupos`, la asociación no cambia. |
| `GET /api/v1/notificaciones/grupos/` | `view_grupo` | 200, página | Misma paginación. `filter_backends = []`. |
| `POST /api/v1/notificaciones/grupos/` | `add_grupo` | 201, un objeto | |
| `GET /api/v1/notificaciones/grupos/<int:pk>/` | `view_grupo` | 200, un objeto | pk inexistente: 404 |
| `PUT` o `PATCH /api/v1/notificaciones/grupos/<int:pk>/` | `change_grupo` | 200, un objeto | Solo `nombre`. |

Objeto destinatario:

```json
{"id": 1, "nombre": "Ana", "correo": "ana@enorchile.cl", "activo": true, "grupos": ["Turno A"]}
```

`grupos` es la lista de `nombre`, ordenada por `nombre` ascendente. No es una lista de ids. En el alta y en el PUT es la lista completa (puede ir vacía). Un nombre repetido en la lista deja una sola asociación. No se hace strip de `nombre` ni de `correo`. Si `activo` no viene en el alta, queda `true`.

Objeto grupo: `{"id": 1, "nombre": "Turno A"}`. Sin destinatarios.

Nombres de URL: `notificaciones-destinatario-list`, `notificaciones-destinatario-detail`, `notificaciones-grupo-list`, `notificaciones-grupo-detail`.

Vistas: `DestinatarioListCreateView`, `DestinatarioRetrieveUpdateView`, `GrupoListCreateView`, `GrupoRetrieveUpdateView`. Serializers: `DestinatarioSerializer`, `GrupoSerializer`. Sin `ordering` en la vista: manda el `Meta.ordering` del modelo. `DELETE` no está implementado (405). No hay rutas de plantillas ni de envíos.

Con `USE_DRF` en false no se incluye `notificaciones.urls`. El admin y `notificar` siguen.

## Errores

- Sin credenciales: 401. Autenticado sin el permiso del método: 403, también en el detalle (antes de mirar si el pk existe).
- 400 de DRF, `{"campo": ["mensaje"]}`, y la base no cambia. La validación de `grupos` corre antes de `create` y de `update`.
- Correo vacío o rechazado por `EmailValidator`: 400 en `correo`. Las pruebas no comparan ese texto (Django lo traduce).
- Un nombre de `grupos` que no existe: 400 en `grupos`, el mensaje contiene ese nombre, y no se guarda nada. Si había otros campos en el mismo PATCH, tampoco se aplican.
- `nombre` de grupo repetido: 400 y no se crea otro.
- `NotificacionError` con los textos de arriba. El fallo de `send_mail` no es esa excepción: va en `fallidos`.

## Variables y versiones

- Ninguna variable de entorno nueva y ninguna dependencia nueva.
- Verificación de la spec, en verde al integrar las dos ramas: `poetry run pytest notificaciones/tests.py --rootdir=. -c pyproject.toml`. Black e isort.
- Brief 1, en su worktree: el mismo comando.
- Brief 2, en su worktree: `poetry run pytest notificaciones/pruebas_api.py --rootdir=. -c pyproject.toml`. Puede fallar solo porque el brief 1 todavía no está en ese árbol (`notificaciones.models` o el app no instalado). Ese fallo se reporta; no se copia código del otro brief.

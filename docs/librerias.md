# Librerías

Están declaradas en el `pyproject.toml` de este proyecto. Una librería nueva entra con `poetry add`. Aquí va para qué está cada una y dónde se conecta. El uso fino está en la documentación oficial.

## Siempre activas

| Librería | Para qué está | Dónde |
|---|---|---|
| [Django](https://docs.djangoproject.com/en/5.2/) | Proyecto, admin, auth, migraciones | `manage.py`, `settings/` |
| [django-auditlog](https://django-auditlog.readthedocs.io/) | Guarda quién cambió un modelo registrado | app `auditlog`; middleware en `template_django_standalone/middleware.py`; `auditlog.register(User)` en `users/models.py` |
| [django-timestampable](https://github.com/xgeekshq/django-timestampable) | `created_at`, `updated_at` y `deleted_at` en el usuario | `User` hereda `Timestampable` y `SoftDeletes` |
| [django-cors-headers](https://github.com/adamchainz/django-cors-headers) | El front en otro origen puede llamar la API | `CorsMiddleware` y `CORS_*` en `base.py` |
| [WhiteNoise](https://whitenoise.readthedocs.io/) | Sirve estáticos sin Nginx. En production, también el manifest comprimido | middleware y `STORAGES` |
| [django-extensions](https://django-extensions.readthedocs.io/) | Comandos extra. `show_urls` lista las rutas | app instalada |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Lee `.env` al cargar settings | `load_dotenv` en `base.py` |
| [Gunicorn](https://docs.gunicorn.org/) | Proceso HTTP si se despliega sin `runserver` | comando `run_gunicorn` |

El campo `deleted_at` queda en la tabla. El `DELETE` de la API borra la fila: el manager del usuario es el de Django auth, no el de soft-delete de la librería. Si el proyecto debe ocultar filas en vez de borrarlas, hay que seguir la doc de django-timestampable y cambiar el manager.

### auditlog, lo mínimo

1. La app `auditlog` está en `INSTALLED_APPS` (antes de las apps propias).
2. `AuditlogMiddleware` corre después de `AuthenticationMiddleware`, para que el actor sea el usuario ya resuelto.
3. Cada modelo que quieras historiar llama `auditlog.register(Modelo)` al importar el `models.py`. En el usuario, `password` va en `mask_fields` para no guardar el hash en claro en el log.

`migrate` crea las tablas `auditlog_logentry`. Consultarlas: [auditlog usage](https://django-auditlog.readthedocs.io/en/latest/usage.html).

## Activadas con `USE_DRF=true` (el default)

`USE_DRF` se lee en `base.py`. Con `true` se agregan estas apps y existen `REST_FRAMEWORK` y `SIMPLE_JWT`. Las rutas `/api/v1/` solo se montan si el flag está activo (`template_django_standalone/urls.py`).

| Librería | Para qué está | Dónde |
|---|---|---|
| [Django REST framework](https://www.django-rest-framework.org/) | API JSON, permisos, paginación | `REST_FRAMEWORK` en `base.py`, vistas en `users/views.py` |
| [simplejwt](https://django-rest-framework-simplejwt.readthedocs.io/) | Login por access/refresh | `POST /api/v1/token/` y `SIMPLE_JWT` |
| [drf-yasg](https://drf-yasg.readthedocs.io/) | Swagger y Redoc. Necesita `setuptools` (también en el `pyproject.toml`) porque importa `pkg_resources` | `/api/v1/docs/` y `/api/v1/redoc/` |
| [django-filter](https://django-filter.readthedocs.io/) | Filtros por query string | `UserFilter` en `users/filters.py`; backend por defecto en `REST_FRAMEWORK` |

Paginación por defecto: `PageNumberPagination`, 20 por página (`?page=2`).

Filtro de ejemplo en el listado de usuarios:

```http
GET /api/v1/users/?email=ana@enorchile.cl&is_active=true&search=ana&ordering=-created_at
```

`email` e `is_active` son match exacto (django-filter). `search` e `ordering` son de DRF. Para un `icontains` u otro lookup, el camino está en [FilterSet](https://django-filter.readthedocs.io/en/stable/ref/filterset.html). Copia `UserFilter` en la app nueva y asígnalo con `filterset_class`.

## Apagar DRF

En `.env`:

```bash
USE_DRF=false
```

Quedan Django, el admin, auditlog, timestamps, CORS, WhiteNoise, `/` y la base de datos. Dejan de cargarse `rest_framework`, simplejwt, drf-yasg y django-filter, y desaparecen `/api/v1/`. El login pasa a ser el del admin (`/admin/`).

`USE_DRF=false` no las quita del `pyproject.toml`: siguen instaladas y dejan de cargarse en Django.

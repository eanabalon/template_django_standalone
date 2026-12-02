# Autorización

Hay dos entradas: el admin de Django (sesión) y la API (JWT). Las dos usan el mismo usuario (`users.User`, el email es el login) y los mismos grupos de `django.contrib.auth`.

Documentación de Django: [Permissions and authorization](https://docs.djangoproject.com/en/5.2/topics/auth/default/#permissions-and-authorization).
Documentación de DRF: [Permissions](https://www.django-rest-framework.org/api-guide/permissions/).

## Login de la API

```http
POST /api/v1/token/
Content-Type: application/json

{"email": "ana@enorchile.cl", "password": "********"}
```

Respuesta: `access` y `refresh`. El resto de la API pide:

```http
Authorization: Bearer <access>
```

`POST /api/v1/token/refresh/` recibe `{"refresh": "<refresh>"}`.

El access dura 30 días (`SIMPLE_JWT` en `base.py`). Es el mismo criterio que tickets y monitor. Bájalo en el proyecto nuevo si el dato es más sensible.

`GET /api/v1/user/me/` devuelve el usuario, la lista `groups` y los `permissions` (codenames, los del grupo más los asignados directo al usuario).

`GET /` no pide token. Sirve para saber si el proceso está arriba.

Swagger (`/api/v1/docs/`) y Redoc están públicos, igual que en tickets. Si el proyecto no debe mostrar el esquema sin login, cambia `public=True` en `template_django_standalone/urls.py`. Cómo proteger el esquema: [drf-yasg](https://drf-yasg.readthedocs.io/en/stable/security.html).

## Permiso por defecto de la API

Con DRF activo, toda vista que no diga otra cosa exige usuario autenticado (`IsAuthenticated`).

Las vistas de usuarios y de grupos suman `DjangoModelPermissions`. Ese permiso mira el método HTTP y el modelo de la vista:

| Método | Permiso que exige |
|---|---|
| GET | `view_<modelo>` |
| POST | `add_<modelo>` |
| PUT, PATCH | `change_<modelo>` |
| DELETE | `delete_<modelo>` |

Un superuser pasa siempre. El resto necesita el codename, por grupo o directo.

## Grupos que crea `migrate`

`users/permisos_iniciales_global.py` escucha `post_migrate` y hace `get_or_create` de cuatro grupos. Después llama `permissions.set(...)`: **reemplaza** los permisos de esos grupos. Si alguien los edita en el admin, el próximo `migrate` los deja otra vez así.

Los codenames se juntan por prefijo, de todas las apps instaladas. Un modelo nuevo, después de `makemigrations` y `migrate`, entra solo en los grupos cuyo prefijo corresponda.

| Grupo | Prefijos |
|---|---|
| Administrador General | `add_`, `change_`, `delete_`, `view_`, `download_`, `import_`, `validate_` |
| Operador | los mismos, sin `delete_` |
| Auditor | `view_` |
| cliente | `view_`, `download_` |

`download_`, `import_` y `validate_` no los crea Django solo. Aparecen cuando un modelo declara esos permisos en `Meta.permissions`. Hasta entonces la lista de ese prefijo va vacía y el grupo igual se crea.

## Qué pide cada ruta

| Ruta | Permiso |
|---|---|
| `GET /` | ninguno |
| `POST /api/v1/token/` y `token/refresh/` | ninguno |
| `GET /api/v1/user/me/` | autenticado |
| `GET /api/v1/users/` | `view_user` |
| `POST /api/v1/users/` | `add_user` |
| `GET /api/v1/users/<id>/` | `view_user` |
| `PUT` o `PATCH /api/v1/users/<id>/` | `change_user` |
| `DELETE /api/v1/users/<id>/` | `delete_user` |
| `PATCH /api/v1/users/<id>/grupos/` | `change_user` |
| `PATCH /api/v1/groups/<id>/permisos/` | `change_group` |

Ejemplo para sumar un grupo a un usuario (hace falta `change_user`):

```http
PATCH /api/v1/users/5/grupos/
Authorization: Bearer <access>
Content-Type: application/json

{"agregar": ["Auditor"], "quitar": ["Operador"]}
```

Ejemplo para retocar permisos de un grupo (hace falta `change_group`). El próximo `migrate` puede pisar este cambio en los cuatro grupos de arriba:

```http
PATCH /api/v1/groups/3/permisos/
Authorization: Bearer <access>
Content-Type: application/json

{"agregar": ["view_user"], "quitar": ["delete_user"]}
```

## Primer usuario

`createsuperuser` crea un usuario con `is_staff`, `is_superuser` e `is_superadmin`. Con eso entra al admin y a la API sin estar en un grupo.

Para un usuario normal: créalo en el admin o con `POST /api/v1/users/`, y asígnale un grupo. Sin grupo, `IsAuthenticated` lo deja pasar a `/api/v1/user/me/`, y `DjangoModelPermissions` le responde 403 en el listado de usuarios.

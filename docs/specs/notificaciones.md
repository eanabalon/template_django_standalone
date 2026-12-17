# Spec: notificaciones

## Objetivo
Una app `notificaciones` para registrar destinatarios, asociarlos a grupos y lanzar, desde
cualquier código del proyecto, un correo a los destinatarios activos de un grupo a partir de
una plantilla.

## Contexto
- No existe app de notificaciones ni configuración de correo. Apps actuales: `users`, `production`.
- La API vive bajo `/api/v1/` solo con `USE_DRF=true`. Vistas de datos: `IsAuthenticated` +
  `DjangoModelPermissions`. Sin token, 401. Sin el permiso del método, 403.
- `post_migrate` reparte los permisos de los modelos nuevos a los cuatro grupos existentes.
- Esta plantilla no tiene Redis ni worker. Reglas: `AGENTS.md`, `docs/autorizacion.md`.

## Decisiones fijadas
- App `notificaciones`. Rutas: `/api/v1/notificaciones/destinatarios/` y
  `/api/v1/notificaciones/grupos/` (GET, POST, y PUT/PATCH por id). También en el admin.
- Destinatario: `nombre` (obligatorio), `correo` (obligatorio, no único), `activo` (default true).
  Todos son correo: no hay campo de canal.
- Grupo: `nombre` único. Plantilla (solo admin): `nombre` único, `asunto`, `cuerpo`.
- En el alta y en la edición del destinatario, `grupos` es la lista completa de nombres de grupo.
  Un PATCH que no trae `grupos` no cambia la asociación. Un nombre de grupo que no existe responde 400
  y no guarda. El correo vacío o inválido para `EmailValidator` de Django responde 400 y no guarda.
- `notificar(grupo, plantilla, contexto)` busca grupo y plantilla por nombre único. El contexto es uno
  por llamada: todos los destinatarios activos de ese grupo reciben el mismo asunto y el mismo cuerpo.
- Los huecos del asunto y del cuerpo son de `str.format`: `{planta}`. Una clave del contexto que el
  texto no usa se ignora.
- Solo los activos entran en el envío. Un inactivo no genera intento ni aparece en el retorno.
- Un grupo sin destinatarios activos es éxito: `{"enviados": [], "fallidos": []}`, sin excepción y
  sin filas de envío.
- Si el grupo no existe, la plantilla no existe, falta una clave que el texto usa, o el texto no se
  puede formatear, lanza `NotificacionError`, no envía ningún correo y no guarda filas.
- Si un correo falla, sigue con el resto. Retorno:

  `{"enviados": ["ana@enorchile.cl"], "fallidos": [{"correo": "ben@enorchile.cl", "error": "texto"}]}`

  Aunque fallen todos, no lanza: el fallo de transporte va en `fallidos`.
- Cada intento (un correo a un destinatario activo) queda en base: grupo, plantilla, destinatario,
  correo, resultado (`enviado` o `fallido`), error y momento. Ese modelo también está en el admin.
- Destinatario, grupo y plantilla se registran en auditlog. El registro de envío no.
- En todos los entornos, `EMAIL_BACKEND` es `django.core.mail.backends.locmem.EmailBackend` y
  `DEFAULT_FROM_EMAIL` es `notificaciones@localhost`. No hay SMTP.

## Lo que sí
- App, migración, modelos, admin, `notificar` y la API de destinatarios y grupos.
- Pruebas de los criterios.

## Lo que no
- No implementa otro canal ni un campo de canal.
- No expone plantillas ni el registro de envíos en la API.
- No borra destinatarios ni grupos por API. No agrega filtros ni búsqueda.
- No encola el envío, no agrega librería de correo y no configura SMTP.
- No cambia `users.User` ni los cuatro grupos de `post_migrate`.
- No historiza el registro de envío en auditlog.

## Criterios de aceptación (EARS)
- CUANDO un usuario con permiso de alta envía nombre, correo válido y grupos existentes a
  `POST /api/v1/notificaciones/destinatarios/`, EL SISTEMA DEBE guardarlo, asociarlo a esos grupos
  y responder 201.
- SI el correo falta o `EmailValidator` lo rechaza, O un nombre de `grupos` no existe,
  ENTONCES EL SISTEMA DEBE responder 400 y no guardar.
- CUANDO un usuario con permiso de cambio hace PUT o PATCH de un destinatario o un grupo,
  EL SISTEMA DEBE guardar el cambio y responder 200. Un PATCH sin `grupos` DEBE dejar la asociación igual.
- CUANDO un destinatario activo está en dos grupos y se llama `notificar` con el nombre de uno,
  EL SISTEMA DEBE enviar solo a los activos de ese grupo.
- CUANDO `notificar` recibe un grupo con activos, una plantilla `Aviso {planta}` / `Estado {estado}` y
  el contexto `{"planta": "Colbún", "estado": "falla", "origen": "scada"}`, EL SISTEMA DEBE enviar
  asunto `Aviso Colbún` y cuerpo `Estado falla` a cada activo, ignorar `origen`, devolver esos correos
  en `enviados` y guardar una fila `enviado` por cada uno.
- SI el grupo no existe, la plantilla no existe, falta una clave que el asunto o el cuerpo usan, o el
  texto no se puede formatear, CUANDO se llama `notificar`, ENTONCES EL SISTEMA DEBE lanzar
  `NotificacionError`, no enviar y no guardar filas.
- SI el grupo no tiene destinatarios activos, CUANDO se llama `notificar`, ENTONCES EL SISTEMA DEBE
  devolver `enviados` y `fallidos` vacíos, no lanzar y no guardar filas.
- SI el correo de un destinatario falla, ENTONCES EL SISTEMA DEBE enviar al resto, poner el correo y
  el texto del error en `fallidos`, guardar una fila `fallido` y no lanzar.
- SI no hay token, CUANDO se llama esa API, EL SISTEMA DEBE responder 401.
- SI el usuario autenticado no tiene el permiso del método, ENTONCES EL SISTEMA DEBE responder 403.
- EL SISTEMA DEBE dejar plantillas y envíos fuera de `/api/v1/`. El admin DEBE guardar plantillas
  (nombre único, asunto, cuerpo) y mostrar los envíos.
- CUANDO se crea o edita un destinatario, un grupo o una plantilla, EL SISTEMA DEBE dejar el cambio en auditlog.
- SI `USE_DRF` es false, ENTONCES EL SISTEMA DEBE no montar `/api/v1/notificaciones/`. El admin y
  `notificar` siguen. El backend de correo DEBE ser el de memoria en todos los entornos.

## Cómo se verifica
`poetry run pytest notificaciones/tests.py --rootdir=. -c pyproject.toml` en verde. Black e isort.
El outbox de `django.core.mail` y las filas de envío cubren el lanzamiento. A mano: token, alta por
API, plantilla en el admin y una llamada a `notificar` que deje un correo en el outbox y una fila `enviado`.

## Preguntas abiertas
- Ninguna.

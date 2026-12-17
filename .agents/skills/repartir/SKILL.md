---
name: repartir
description: Divide una spec en un contrato y briefs para builders, en docs/briefs/<tarea>/. Úsala con una spec aprobada, antes de lanzar a nadie.
---

# Repartir el trabajo de una tarea

No escribas código. Paraleliza la lectura; la escritura, solo con contrato.

1. Lee `docs/specs/<tarea>.md`. Si tiene preguntas abiertas que bloquean, detente y lístalas.
2. **El mapa.** Descompón la spec en tareas **por zona de archivos**: dos tareas no tocan el mismo
   archivo. Marca cuáles van en paralelo y cuáles en secuencia:
   - en paralelo si tocan zonas distintas y el contrato ya fija lo que comparten;
   - en secuencia si comparten archivos o si una fija el patrón que la otra copia.
   «No conviene dividirla» también es una respuesta: una tarea chica es un solo brief.
3. **El contrato.** En `docs/briefs/<tarea>/contrato.md`, con `docs/plantillas/contrato.md`, escribe
   primero el `## Mapa` y luego lo que comparten las tareas: nombres, tipos, forma de las respuestas,
   rutas, errores y variables. Revísalo con una pregunta:
   **¿hay algo que dos agentes podrían decidir distinto?** Si la respuesta es sí, todavía no repartas.
4. **Los briefs.** Un `docs/briefs/<tarea>/<tarea>-<n>.md` por tarea, con `docs/plantillas/brief.md`:
   objetivo, archivos que puede tocar, decisiones fijadas, lo que no, cuándo detenerse y reportar, y
   qué entregar.

Responde con el mapa, las rutas creadas y, para cada brief, cómo lanzar a su builder.

---
name: spec-repo
description: Escribe una spec mínima de una tarea en docs/specs/<tarea>.md entrevistando a la persona con pocas preguntas. Úsala antes de repartir.
---

# Spec mínima de una tarea

No escribas código. El objetivo es una página que fije las decisiones antes de soltar al agente.

1. Lee `AGENTS.md` y lo que ya exista en `docs/`. No preguntes lo que esos archivos ya fijan.
2. **Entrevista.** Haz como máximo cinco preguntas, las que más cambien el resultado, **de a una**,
   y espera cada respuesta. Candidatas: alcance (qué sí y qué no), forma de los datos, auth y
   permisos, qué pasa en los errores, qué flujo probar.
3. Redacta `docs/specs/<tarea>.md` con `docs/plantillas/spec.md`, en una página:
   - un criterio de aceptación en EARS por cada «debe»;
   - «Lo que no» siempre con contenido;
   - lo que la persona no supo contestar, en «Preguntas abiertas».
4. No tomes decisiones que no te dieron: si falta una, va a preguntas abiertas.
5. Revísala con las **cinco señales de una spec vacía** y corrígela:
   - frases como «manejar los errores correctamente»;
   - decisiones que nadie te dio;
   - «Lo que no» vacío;
   - criterios que no se pueden ejecutar;
   - preguntas abiertas vacías o triviales.

Responde con la ruta de la spec y sus preguntas abiertas.

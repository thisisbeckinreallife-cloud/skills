# Personalizar el comportamiento del agente

El comportamiento del agente está controlado por **tres archivos**, en orden de cuán seguido se editan:

1. `content/business.yaml` — variables (links, precios, contactos). Editar cuando cambian datos.
2. `content/brief.md` — knowledge base completa (15 secciones del brief). Editar cuando cambia el funnel, los productos, las objeciones, los testimonios, o el tono.
3. `app/prompts/system_prompt.py` (constante `META_RULES`) — meta-reglas y protocolo de markers. Solo tocar si quieres cambiar el comportamiento estructural del bot.

## 1. Cambiar precios o links — `content/business.yaml`

Es el archivo más fácil. Estructura:

```yaml
prices:
  diagnostico_eur: 127
  shift_full_eur: 1997
  shift_coupon_single_eur: 787
  # ...

links:
  diagnostico_checkout: "https://reprogramacionsubconsciente.es/diagnostico"
  shift_checkout: "https://reprogramacionsubconsciente.es/the-shift"
  # ...

coupon:
  window_hours: 24
  reactivation_limit: 1
```

Cualquier valor que cambies aquí se interpola automáticamente en `brief.md` donde aparezca `{{prices.shift_coupon_single_eur}}` etc.

**Después de cambiar:** redeploy en Railway (`git push` o desde la UI). El backend recarga el YAML al arrancar.

## 2. Cambiar el contenido del brief — `content/brief.md`

Este archivo es la **knowledge base completa** del agente. Las 15 secciones del brief operativo:

1. Reglas inviolables
2. Contexto (Lara Lawn, Inneraxis)
3. ICP — Perfil ideal del lead
4. Método Inneraxis
5. Productos y precios del funnel
6. Funnel evergreen completo
7. Manual de objeciones
8. Estructura de conversación
9. Tono, estilo y vocabulario
10. Testimonios reales (verbatim)
11. Ejemplos de conversación
12. Información operativa
13. Métricas que el agente debe registrar

### Reglas para editarlo

- **Mantén la estructura de secciones.** El agente está acostumbrado a esa organización.
- **Variables interpolables:** usa `{{section.key}}` (ej: `{{prices.shift_coupon_single_eur}}`) para valores que vienen de `business.yaml`. NO hardcodees precios o links en `brief.md` — pónlos en el YAML.
- **Testimonios:** SOLO los del archivo. Si añades un testimonio aquí, asegúrate de que sea real (publicado en web/redes).
- **NUNCA elimines** la sección "Reglas inviolables" (sección 1) ni la "DISCLAIMER LEGAL" del Diagnóstico — Meta y Stripe pueden penalizar afirmaciones de salud no respaldadas.

### Después de cambiar

- Redeploy en Railway.
- Test smoke: `bash scripts/simulate_manychat.sh "..."` con frases relacionadas al cambio.
- Para verificar que Claude está usando la info nueva: pregúntale algo específico del cambio.

## 3. Cambiar testimonios — `content/testimonials.yaml`

Estructura por categoría. Solo añade testimonios reales y publicados:

```yaml
velocidad_resultados:
  - quote: "Texto del testimonio entre comillas"
    author: "Nombre"
    age: 42                # opcional
    location: "Madrid"     # opcional
```

> Importante: el agente cita testimonios del `brief.md` (sección 10). Este archivo `testimonials.yaml` es para uso programático futuro (ej: random suggestion en flows específicos). Por ahora, si añades un testimonio nuevo, agrégalo TAMBIÉN en `brief.md` sección 10 para que Claude lo conozca.

## 4. Cambiar comportamiento estructural — `META_RULES` en `app/prompts/system_prompt.py`

Solo tocar si quieres:
- Cambiar el formato de los markers que Claude emite.
- Añadir un nuevo tipo de marker (ej: `[SCHEDULE: fecha]`).
- Cambiar los triggers de handoff a humano.
- Cambiar reglas de adaptación regional o racional/espiritual.

**Si añades un nuevo marker:**
1. Documéntalo en `META_RULES`.
2. Añade lógica de parsing en `app/services/marker_parser.py` (regex, validación, mapping a action).
3. Añade lógica de aplicación en `app/services/lead_state.py`.
4. Añade test en `tests/test_marker_parser.py` y `tests/test_lead_state.py`.
5. Si la action se exporta a ManyChat, asegúrate de que el flow en ManyChat lo maneja.

## Validar cambios antes de deploy

```bash
# Type checks + lint
ruff check app/

# Tests
pytest -v

# Test que la interpolación funciona
pytest tests/test_prompt_builder.py -v

# Smoke test local
docker compose up --build
bash scripts/simulate_manychat.sh "frase relacionada con tu cambio"
```

## Workflow recomendado para iterar el prompt

1. Mira conversaciones reales en la BD (`docs/observability.md` tiene queries útiles).
2. Identifica respuestas que no te gustaron.
3. Diagnóstica: ¿faltaba info en el brief? ¿faltaba un trigger de handoff? ¿faltaba un ejemplo?
4. Edita `brief.md` o `business.yaml` o `META_RULES`.
5. Reproduce el caso con `simulate_manychat.sh` (usa el subscriber_id real para que cargue el contexto).
6. Si mejora, deploy. Si no, itera.

## Modelo Claude — cuándo cambiar

- **Sonnet 4.6** (default) — recomendado. Balance calidad/latencia.
- **Haiku 4.5** — si latencia es crítica (>4s al usuario), o si volumen es muy alto (5x más barato). Cambia `CLAUDE_MODEL=claude-haiku-4-5` en Railway.
- **Opus 4.7** — solo si tienes leads de alto valor y quieres máxima calidad en cierres. Latencia ~7-9s, cerca del límite ManyChat. Cambia `CLAUDE_MODEL=claude-opus-4-7`.

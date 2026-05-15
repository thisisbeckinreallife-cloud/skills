# Observabilidad y métricas

Las métricas de la **Sección 13 del brief** se registran automáticamente:

- En la tabla `leads`: estado actual de cada lead (funnel_stage, coupon_status, profile_axis, country, product_interest, custom_facts JSON).
- En la tabla `messages`: historial completo de mensajes user/assistant.
- En la tabla `events`: log de eventos discretos (objection_raised, stage_change, coupon_reactivated, handoff, product_interest).

Este doc tiene queries SQL listas para copy-paste.

## Acceder a la BD

**Local:**
```bash
sqlite3 data/setter.db
.headers on
.mode column
```

**Railway (producción):**
```bash
railway run sqlite3 /data/setter.db
```

## Queries útiles

### Lista de leads activos

```sql
SELECT
    id, first_name, country, profile_axis,
    funnel_stage, coupon_status, product_interest,
    datetime(updated_at, 'localtime') AS last_active
FROM leads
ORDER BY updated_at DESC
LIMIT 50;
```

### Distribución por etapa del funnel (snapshot)

```sql
SELECT funnel_stage, COUNT(*) AS leads
FROM leads
GROUP BY funnel_stage
ORDER BY leads DESC;
```

### Tasa de conversión por etapa

```sql
WITH counts AS (
    SELECT funnel_stage, COUNT(*) AS n FROM leads GROUP BY funnel_stage
)
SELECT
    funnel_stage,
    n,
    ROUND(100.0 * n / (SELECT SUM(n) FROM counts), 2) AS pct
FROM counts
ORDER BY n DESC;
```

### Objeciones más frecuentes

```sql
SELECT
    json_extract(payload, '$.category') AS objection,
    COUNT(*) AS times
FROM events
WHERE event_type = 'objection_raised'
GROUP BY objection
ORDER BY times DESC;
```

### Handoffs por razón

```sql
SELECT
    json_extract(payload, '$.reason') AS reason,
    COUNT(*) AS times
FROM events
WHERE event_type = 'handoff'
GROUP BY reason
ORDER BY times DESC;
```

### Distribución racional vs espiritual

```sql
SELECT profile_axis, COUNT(*) AS leads
FROM leads
WHERE profile_axis IS NOT NULL
GROUP BY profile_axis;
```

### Mezcla por país

```sql
SELECT country, COUNT(*) AS leads
FROM leads
WHERE country IS NOT NULL
GROUP BY country
ORDER BY leads DESC;
```

### Cupones reactivados (últimos 7 días)

```sql
SELECT id, first_name, datetime(coupon_reactivated_at, 'localtime') AS reactivated_at
FROM leads
WHERE coupon_reactivated_at IS NOT NULL
  AND coupon_reactivated_at > datetime('now', '-7 days')
ORDER BY coupon_reactivated_at DESC;
```

### Conversaciones por longitud (¿dónde se atascan los leads?)

```sql
SELECT
    l.funnel_stage,
    COUNT(m.id) AS msg_count,
    l.id
FROM leads l
LEFT JOIN messages m ON m.lead_id = l.id
GROUP BY l.id, l.funnel_stage
ORDER BY msg_count DESC
LIMIT 20;
```

### Top 5 leads con más mensajes (probable atasco / hot leads)

```sql
SELECT
    l.id, l.first_name, l.funnel_stage,
    COUNT(m.id) AS msg_count,
    datetime(l.updated_at, 'localtime') AS last_active
FROM leads l
JOIN messages m ON m.lead_id = l.id
GROUP BY l.id
ORDER BY msg_count DESC
LIMIT 5;
```

### Ver toda la conversación de un lead

```sql
SELECT role, content, datetime(created_at, 'localtime') AS at
FROM messages
WHERE lead_id = 'sub_XXX'
ORDER BY id ASC;
```

### Custom facts por lead

```sql
SELECT id, first_name, custom_facts
FROM leads
WHERE custom_facts != '{}'
ORDER BY updated_at DESC
LIMIT 20;
```

Para parsear el JSON específico:

```sql
SELECT
    id, first_name,
    json_extract(custom_facts, '$.dolor_principal') AS dolor,
    json_extract(custom_facts, '$.tiempo_terapia_previa') AS terapia_previa,
    json_extract(custom_facts, '$.libro_leido') AS libro
FROM leads;
```

## Logs estructurados

El backend usa logging estándar de Python con formato `%(asctime)s %(levelname)s %(name)s %(message)s`.

Eventos clave que se loggean:
- `startup_complete` — al arrancar.
- `rate_limited subscriber=***XXXX` — cuando alguien excede el rate limit.
- `claude_timeout`, `claude_rate_limit`, `claude_status_error`, `claude_unexpected_error` — errores de Claude (siempre con fallback al usuario).
- `summarize_failed` — el summarizer en background falló (no afecta al usuario).

Los teléfonos siempre aparecen redactados a los últimos 4 dígitos (`***XXXX`).

En Railway: **Service → Logs**, filtrable por nivel.

## Alertas que conviene montar (futuro)

- Tasa de `handoff_human` > X por hora → revisar si Claude está fallando en escenarios concretos.
- Tasa de `ai_timeout` / `ai_error` > X% → cambiar a modelo más rápido o subir timeout.
- Subscribers con coupon_status='reactivated' > 24h sin compra → reactivación falló como conversión, evaluar.
- Funnel stage stuck en `shift_coupon_active` > 48h → el cupón debería haber vencido en ManyChat, revisar el flow.

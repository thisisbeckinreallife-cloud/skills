# Setter/Closer IA — The Shift (WhatsApp + ManyChat + Claude)

Agente IA en Python que atiende WhatsApp como **setter/closer profesional** para el funnel evergreen de **Lara Lawn / Inneraxis Institute / The Shift**.

```
Libros → Diagnóstico 127€ → The Shift 787€ (cupón 24h) / 1.997€ sin → Recode 27€ (downsell)
```

ManyChat se conecta nativamente a WhatsApp Business API y, en cada mensaje entrante, llama a este backend con su bloque **External Request**. El backend ejecuta Claude (Sonnet 4.6) con el brief operativo del negocio como knowledge base, parsea los markers que Claude emite (HANDOFF, STAGE, COUPON, REMEMBER, METRIC, PRODUCT_INTEREST), actualiza el estado del lead en SQLite y devuelve la respuesta en formato Dynamic Block v2 para que ManyChat la envíe por WhatsApp.

## Arquitectura

```
WhatsApp user
  ↔ WhatsApp Business API (Meta)
  ↔ ManyChat  (flow + External Request)
  ↔ FastAPI backend en Railway
      ├─ verifica X-Webhook-Secret
      ├─ carga lead + historial desde SQLite
      ├─ construye system prompt cacheado (META_RULES + brief.md interpolado)
      ├─ AsyncAnthropic.messages.create  (Sonnet 4.6, timeout 8s, max_tokens 500)
      ├─ parsea markers → ejecuta acciones (set_field, add_tag)
      ├─ persiste mensaje + actualiza FSM del lead
      └─ devuelve DynamicBlockOut v2
  ↔ ManyChat envía mensajes y actualiza fields/tags del subscriber
```

## Quickstart local (5 minutos)

```bash
# 1. Clona el repo y entra al directorio
git checkout claude/whatsapp-manychat-integration-ihpZ3

# 2. Copia el archivo de entorno y rellena las claves
cp .env.example .env
# Edita .env:
#   ANTHROPIC_API_KEY=sk-ant-...
#   WEBHOOK_SECRET=<algo fuerte, ej: $(python -c "import secrets;print(secrets.token_urlsafe(32))")>

# 3. Levanta el servidor
docker compose up --build

# 4. En otra terminal, smoke test:
bash scripts/simulate_manychat.sh "Hola, llevo años con ansiedad"
bash scripts/simulate_manychat.sh "Llevo 6 años en terapia"
bash scripts/simulate_manychat.sh "Es caro"
bash scripts/simulate_manychat.sh "Quiero hablar con Lara directamente"  # → debe disparar HANDOFF

# 5. Inspecciona estado del lead en la BD:
sqlite3 data/setter.db "SELECT * FROM leads; SELECT event_type, payload FROM events ORDER BY id DESC;"

# 6. Tests
pip install -e ".[dev]"
pytest -v
```

## Estructura del proyecto

```
.
├── app/                    # backend FastAPI
│   ├── main.py             # webhook /webhook/manychat, /health
│   ├── config.py           # Settings (pydantic-settings)
│   ├── deps.py             # DI: db, business config, claude client, rate limiter
│   ├── schemas/            # Pydantic in/out (manychat, business)
│   ├── services/           # claude_client, conversation, marker_parser, lead_state,
│   │                       # manychat_formatter, prompt_builder, rate_limit
│   ├── db/                 # engine (aiosqlite), migrations, repo
│   └── prompts/            # system_prompt (META_RULES + render_brief), summarizer
├── content/                # → EDITAR AQUÍ ←
│   ├── brief.md            # knowledge base completa del agente (las 15 secciones)
│   ├── business.yaml       # links, precios, contactos
│   └── testimonials.yaml   # testimonios verbatim citables
├── tests/                  # pytest (marker_parser, lead_state, webhook E2E, ...)
├── scripts/                # simulate_manychat.sh, seed_demo_lead.py
├── docs/                   # guías paso a paso (ManyChat, WhatsApp, deploy, ...)
├── data/                   # gitignored — SQLite vive aquí
├── Dockerfile
├── docker-compose.yml
├── railway.toml
├── pyproject.toml
└── .env.example
```

## Cómo personalizar el agente

Tres archivos manejan toda la personalización del comportamiento del agente:

1. **`content/brief.md`** — knowledge base operativa. Las 15 secciones del brief: reglas inviolables, ICP, método, productos, manual de objeciones, testimonios, tono. Editar este archivo cambia lo que el agente sabe y dice. Ver `docs/prompt-customization.md`.

2. **`content/business.yaml`** — variables interpolables (links de checkout, precios, contactos). Cambiar precios o links NO requiere editar el brief: ahí están como `{{prices.shift_coupon_single_eur}}` etc.

3. **`app/prompts/system_prompt.py` (META_RULES)** — meta-reglas del agente y protocolo de markers. Solo tocar si se quiere cambiar el comportamiento estructural (no el contenido).

## Documentación

**Para arrancar rápido (recomendado empezar por Instagram):**
- [`docs/instagram-setup.md`](docs/instagram-setup.md) ⚡ — **vía más rápida**: IG funciona en plan gratis de ManyChat, sin número dedicado, sin verificación de negocio
- [`docs/manychat-flow-template.md`](docs/manychat-flow-template.md) — body JSON, headers y mapping listos para copy-paste

**Para WhatsApp (cuando estés contento con IG):**
- [`docs/whatsapp-setup.md`](docs/whatsapp-setup.md) — conectar WhatsApp Business API a ManyChat (requiere ManyChat Pro + número dedicado)
- [`docs/manychat-setup.md`](docs/manychat-setup.md) — flow ManyChat enfocado en WhatsApp

**Operación:**
- [`docs/prompt-customization.md`](docs/prompt-customization.md) — cómo editar el brief y los precios sin romper nada
- [`docs/deployment-railway.md`](docs/deployment-railway.md) — desplegar en Railway paso a paso
- [`docs/observability.md`](docs/observability.md) — queries SQL para métricas, conversión por etapa, objeciones frecuentes

## Prerrequisitos según canal

**Instagram (vía rápida — empezar aquí):**
- Cuenta de Instagram Business o Creator (gratis, se convierte en la app de IG).
- Vinculada a una página de Facebook.
- Cuenta **ManyChat free o Pro** (IG funciona en el free).
- API key de Anthropic.
- Cuenta Railway (o equivalente).

**WhatsApp (paso 2, cuando ya validaste por IG):**
- **ManyChat Pro** (~$15/mes) — el plan gratis NO incluye WhatsApp.
- **Número telefónico dedicado** que NO esté registrado en WhatsApp normal ni Business app.
- **Facebook Business Manager** verificado (obligatorio a partir de ~50 conversaciones/día).

## Modelos y costes

- **Claude Sonnet 4.6** por defecto — balance óptimo de calidad y latencia para setter/closer.
- **Claude Haiku 4.5** para el summarizer en background (resume historial largo, no afecta al webhook).
- **Prompt caching** activado en los dos bloques del system prompt → hit rate >80% tras los primeros leads → ahorro significativo.
- Estimación: ~$0.005 - $0.015 por conversación de Claude (varía con longitud).
- WhatsApp/Meta: ~$0.005 - $0.10 por conversación según país. Primeras 1.000 service conversations/mes gratis.

## Cómo funciona el protocolo de markers

Claude emite markers al final de cada respuesta. El backend los parsea y los ELIMINA antes de enviar al usuario por WhatsApp:

| Marker | Efecto |
|---|---|
| `[HANDOFF: <reason>]` | Añade tag `handoff_human`, cambia stage a `handoff`, guarda razón |
| `[STAGE: <stage>]` | Actualiza `funnel_stage` del lead (valida contra enum) |
| `[COUPON: reactivate]` | Reactiva cupón (FSM valida que sea la primera vez; si no, dispara handoff) |
| `[REMEMBER: key=value]` | Guarda fact en `custom_facts` del lead (y como custom field en ManyChat) |
| `[METRIC: objection=<cat>]` | Registra evento, añade tag `obj_<cat>` |
| `[PRODUCT_INTEREST: <prod>]` | Marca producto de interés |

Ver detalle completo en `app/prompts/system_prompt.py` (META_RULES).

## Seguridad

- Autenticación por header `X-Webhook-Secret` con `hmac.compare_digest`.
- Todas las secrets en env vars; `.env` gitignored.
- Pydantic v2 valida payloads in/out; malformados → 400.
- Rate limit in-memory por `subscriber_id` (8 msg/min por defecto, configurable).
- Logs estructurados con teléfonos redactados a últimos 4 dígitos.

## Estado actual y próximos pasos

✅ Sprint 1 (este repo): WhatsApp via ManyChat funcional end-to-end.

🔜 Próximos sprints (no incluidos):
- IG DM / web chat / email (misma API, distintos triggers en ManyChat).
- Dashboard de métricas (la tabla `events` ya registra todo lo necesario, falta UI).
- Plantillas WhatsApp aprobadas por Meta para re-enganche fuera de 24h.
- Auto-pruebas de regresión con casos sintéticos (cada release).

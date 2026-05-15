# Desplegar en Railway

Railway es la opción recomendada por su simplicidad: deploy en 5 minutos desde GitHub, volumen persistente para SQLite, HTTPS automático, UI clara de secrets.

## Pasos

### 1. Crea el proyecto en Railway

1. https://railway.app → "New Project" → "Deploy from GitHub repo".
2. Conecta tu cuenta GitHub si no lo has hecho.
3. Selecciona el repo `skills` y la branch `claude/whatsapp-manychat-integration-ihpZ3` (o `main` cuando hagas merge).
4. Railway detecta el `Dockerfile` automáticamente.

### 2. Añade el volumen persistente para SQLite

1. En tu service Railway → **Settings → Volumes**.
2. Añade un volumen montado en `/data` (tamaño 1GB es más que suficiente para empezar; cuesta ~$0.25/mes).
3. El `railway.toml` ya lo declara, pero verifica que el path sea `/data`.

### 3. Configura las variables de entorno

En tu service Railway → **Variables**:

```
ANTHROPIC_API_KEY=sk-ant-...
WEBHOOK_SECRET=<genera uno con: python -c "import secrets;print(secrets.token_urlsafe(32))">
CLAUDE_MODEL=claude-sonnet-4-6
SUMMARIZER_MODEL=claude-haiku-4-5
DATABASE_PATH=/data/setter.db
LOG_LEVEL=INFO
RATE_LIMIT_PER_MIN=8
```

### 4. Deploy

Railway hace deploy automáticamente al detectar el push. Verifica:

1. **Build logs** → debe completarse sin errores.
2. **Deploy logs** → debe ver `startup_complete db=/data/setter.db model=claude-sonnet-4-6`.
3. **URL pública** → Railway te asigna `https://<app-name>.up.railway.app`. Verifica:
   ```bash
   curl https://<app-name>.up.railway.app/health
   # → {"status":"ok"}
   ```

### 5. Conecta con ManyChat

Sigue [`manychat-setup.md`](manychat-setup.md):
- URL del External Request: `https://<app-name>.up.railway.app/webhook/manychat`
- Header `X-Webhook-Secret`: el valor que pusiste en Railway

### 6. Inspecciona la BD remota

Para ver el estado de los leads en producción:

```bash
# Instala Railway CLI:
npm install -g @railway/cli
railway login

# Conecta a tu proyecto:
railway link

# Abre la BD remota:
railway run sqlite3 /data/setter.db

# Queries útiles:
sqlite> .headers on
sqlite> .mode column
sqlite> SELECT id, first_name, funnel_stage, coupon_status FROM leads ORDER BY updated_at DESC LIMIT 20;
sqlite> SELECT event_type, COUNT(*) FROM events GROUP BY event_type ORDER BY 2 DESC;
```

## Coste estimado mensual

| Item | Coste |
|---|---|
| Railway Hobby plan (incluye 500h de servicio) | $5 |
| Volumen 1GB | $0.25 |
| Anthropic Claude Sonnet 4.6 (~500 conversaciones/mes, 6 turnos cada una, con caching) | ~$3-8 |
| Meta/WhatsApp (1000 conversaciones de servicio gratis, luego ~$0.005-0.10/conv) | $0-15 |
| ManyChat Pro | $15 |
| **Total estimado** | **~$25-45/mes** |

## Escalar a Postgres (cuando sea necesario)

SQLite con WAL aguanta ~100 conversaciones simultáneas sin problemas. Si pasas de eso, migra a Postgres:

1. Railway → "+ New" → "PostgreSQL" → "Add" (en el mismo proyecto).
2. Railway expone `DATABASE_URL=postgresql://...`.
3. En `app/db/engine.py`, reemplaza `aiosqlite` por `asyncpg` (cambio de ~30 líneas).
4. Migra el schema: el SQL en `app/db/migrations.py` es Postgres-compatible (ajusta `AUTOINCREMENT` → `SERIAL` o `IDENTITY`).
5. Migra los datos: `pgloader` o un script Python rápido.

## Alternativas a Railway

- **Fly.io** — buen free tier, requiere CLI más manual. `fly launch` con el Dockerfile.
- **Render** — similar a Railway. El free tier hace sleep tras 15 min sin tráfico (NO usar en producción, perdería el primer mensaje al despertar).
- **VPS propio (DigitalOcean, Hetzner, etc.)** — más control, más overhead. `docker compose up -d` + reverse proxy con Caddy/Nginx para HTTPS.

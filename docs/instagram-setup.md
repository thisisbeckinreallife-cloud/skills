# Conectar Instagram a ManyChat y configurar el flow con Claude

Esta es la **vía más rápida para probar el bot** porque Instagram en ManyChat:
- Funciona en el **plan gratuito** (WhatsApp requiere Pro de $15/mes).
- No requiere número telefónico dedicado.
- No requiere verificación de Business Manager para empezar.
- La aprobación de Meta es automática si tu cuenta de IG ya es Business/Creator.

Tiempo estimado: **15-25 minutos** si tu cuenta de IG ya es Business y está vinculada a una página de Facebook. Si no, suma 5-10 minutos para esos pasos.

---

## Parte 1 — Prerrequisitos (5 min)

### 1.1 Cuenta de Instagram Business o Creator

Si tu cuenta es personal, convíertela:

1. En la app de Instagram → tu perfil → menú (☰) → **Settings and privacy** → **Account type and tools** → **Switch to professional account**.
2. Elige **Business** (o Creator si prefieres; ambos sirven).
3. Selecciona categoría (ej: "Salud y bienestar mental").

### 1.2 Conecta tu cuenta de IG con una página de Facebook

Meta exige que IG Business esté conectada a una página de Facebook para que ManyChat pueda escuchar los DMs:

1. En IG app → tu perfil → **Edit profile** → **Page** → selecciona o crea una página de Facebook (puede ser una página dummy si no quieres usar FB).
2. Verifica que tienes rol **Admin** en esa página (Facebook → Pages → Settings → Page roles).

### 1.3 Cuenta de Facebook Business Manager (opcional pero recomendado)

Para tener todo organizado en un solo lugar (https://business.facebook.com). Es gratis. Lo necesitarás a partir de cierto volumen.

---

## Parte 2 — Conecta Instagram a ManyChat (5 min)

1. Entra a https://app.manychat.com (registra cuenta gratis si no tienes).
2. Click en **Settings → Channels → Instagram**.
3. Click en **"Connect Instagram"**.
4. Se abre el flujo de Meta:
   - Inicia sesión con la cuenta de Facebook admin de tu página.
   - Selecciona la página de Facebook conectada a tu Instagram.
   - Selecciona tu cuenta de Instagram.
   - Aprueba **todos** los permisos (mensajes, comentarios, leer perfil, etc.) — si rechazas alguno, ManyChat no funcionará bien.
5. Ya está. Verás tu Instagram conectada en ManyChat.

**Verifica:** desde otra cuenta de IG, envíale un DM a tu cuenta. En ManyChat → **Audience → Contacts**, debe aparecer el subscriber.

---

## Parte 3 — Crea los custom fields y tags (3 min)

ManyChat → **Settings → Custom Fields → + New Custom Field**. Crea estos (todos tipo **Text**):

| Field name | Para qué sirve |
|---|---|
| `funnel_stage` | Etapa del funnel (cold, libro_owned, diagnostico_owned, shift_coupon_active, ...) |
| `coupon_status` | Estado del cupón (never_emitted, active, expired, reactivated, used) |
| `product_interest` | Producto de interés (libro1, libro2, diagnostico, shift, recode) |
| `country` | País detectado (ES, MX, AR, CO, CL, PE, EC) |
| `profile_axis` | Perfil del lead (racional, espiritual, mixto) |
| `handoff_reason` | Razón de derivación a humano |
| `dolor_principal` | Dolor declarado por el lead |
| `tiempo_terapia_previa` | Años de terapia previa si lo menciona |
| `libro_leido` | Qué libro leyó (libro1, libro2, ninguno) |

ManyChat → **Settings → Tags → + New Tag**. Crea estos:

- `handoff_human` — dispara workflow de derivación a humano
- `obj_precio` `obj_tiempo` `obj_método` `obj_momento` `obj_escepticismo` `obj_otros` — para reportes de objeciones

---

## Parte 4 — Despliega el backend (10 min)

Salta esta sección si ya está deployado. Si no, mira [`deployment-railway.md`](deployment-railway.md). Necesitas la URL pública `https://<tu-app>.up.railway.app` antes de seguir.

**Genera tu webhook secret:**
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```
Copia el resultado. Ponlo en Railway como `WEBHOOK_SECRET=<valor>` y guárdalo — lo vas a pegar en ManyChat en el siguiente paso.

---

## Parte 5 — Configura el flow en ManyChat (10 min) ⭐

### 5.1 Crea el Automation

1. ManyChat → **Automation → + New Automation → Build from Scratch**.
2. Nómbralo "Claude Setter IG".
3. **Trigger:** elige **"Direct Message"** sobre el canal **Instagram** (la opción aparece sola tras conectar IG).
4. Subtype: **"Default Reply"** — significa "cualquier mensaje que no esté capturado por otro flow". Es lo que queremos para que TODO entre por Claude.

### 5.2 Bloque External Request

Click en **+** → **Actions → External Request**.

**Method:** `POST`

**URL:**
```
https://<tu-app>.up.railway.app/webhook/manychat
```

**Headers** (click "Add Header"):
- Key: `Content-Type` · Value: `application/json`
- Key: `X-Webhook-Secret` · Value: `<el secret que generaste en Parte 4>`

**Body — Custom JSON:**

```json
{
  "subscriber_id": "{{contact_id}}",
  "first_name": "{{first_name}}",
  "last_name": "{{last_name}}",
  "ig_username": "{{user_name}}",
  "last_input_text": "{{last_input_text}}",
  "funnel_stage": "{{cuf_funnel_stage}}",
  "coupon_status": "{{cuf_coupon_status}}",
  "product_interest": "{{cuf_product_interest}}",
  "country": "{{cuf_country}}",
  "profile_axis": "{{cuf_profile_axis}}",
  "entry_channel": "instagram"
}
```

> **Nota:** ManyChat reemplaza `{{...}}` con valores reales del subscriber. Si algún custom field está vacío, ManyChat envía `""` y el backend lo trata como `None`.
> Los `{{cuf_xxx}}` son los custom user fields. Si los nombraste distinto (ej: `funnel_stage` sin prefijo), ajusta. ManyChat permite arrastrar el field desde un menú para insertarlo correctamente.

### 5.3 Response Mapping (lo importante)

Tras configurar el body, ManyChat te pide **"Response Mapping"** — aquí defines qué hacer con el JSON que devuelve nuestro backend. La respuesta tiene esta forma:

```json
{
  "version": "v2",
  "content": {
    "messages": [
      {"type": "text", "text": "Hola Lucia, soy el asistente de Lara..."},
      {"type": "text", "text": "Cuéntame, ¿qué te pasa?"}
    ],
    "actions": [
      {"action": "set_field_value", "field_name": "funnel_stage", "value": "cold"},
      {"action": "set_field_value", "field_name": "profile_axis", "value": "racional"}
    ]
  }
}
```

ManyChat NO ejecuta automáticamente las `actions`; tú tienes que mapearlas. Hay dos formas:

#### Opción A — Mapping mínimo (recomendado para arrancar)

Mapea solo los campos clave a custom fields temporales que vas a usar inmediatamente:

| Variable de respuesta | Save to (custom field) |
|---|---|
| `content.messages[0].text` | `cuf_ai_msg_1` (crea este field nuevo) |
| `content.messages[1].text` | `cuf_ai_msg_2` |
| `content.messages[2].text` | `cuf_ai_msg_3` |
| `content.actions[0].action` | `cuf_ai_action_0` |
| `content.actions[0].field_name` | `cuf_ai_action_0_field` |
| `content.actions[0].value` | `cuf_ai_action_0_value` |
| `content.actions[0].tag_name` | `cuf_ai_action_0_tag` |
| `content.actions[1].*` | similar con sufijo `_1` |
| `content.actions[2].*` | similar con sufijo `_2` |
| `content.actions[3].*` | similar con sufijo `_3` |

(Mapea hasta 4-5 actions. Raramente hay más por turno.)

#### Opción B — Mapping completo (más limpio, requiere más bloques)

Solo recomendable cuando ya domines ManyChat. Itera con condiciones — explicado abajo en la sección de troubleshooting.

### 5.4 Envía los mensajes al usuario

Tras el External Request, añade bloques **Send Message** en serie:

```
[External Request]
   ↓
Send Message ▸ text = {{cuf_ai_msg_1}}
   ↓
[Condition: {{cuf_ai_msg_2}} is not empty?]
   ├─ YES → Send Message ▸ text = {{cuf_ai_msg_2}}
   └─ NO → continuar
       ↓
[Condition: {{cuf_ai_msg_3}} is not empty?]
   ├─ YES → Send Message ▸ text = {{cuf_ai_msg_3}}
   └─ NO → continuar
```

> Si solo hay 1 mensaje, los bloques 2 y 3 se saltan automáticamente.

### 5.5 Aplica las actions

Después de los Send Message, añade bloques para procesar las actions devueltas. Por cada slot (0, 1, 2, 3):

```
[Condition: {{cuf_ai_action_0}} == "set_field_value"?]
   ├─ YES → Action ▸ Set Custom Field
   │         Field: {{cuf_ai_action_0_field}}        ← dinámico, ManyChat soporta esto
   │         Value: {{cuf_ai_action_0_value}}
   └─ NO  → seguir
       ↓
[Condition: {{cuf_ai_action_0}} == "add_tag"?]
   ├─ YES → Action ▸ Add Tag
   │         Tag name: {{cuf_ai_action_0_tag}}      ← dinámico
   └─ NO  → seguir
```

Repite el bloque de arriba para slots 1, 2, 3.

> **Atajo si ManyChat no permite tag dinámico:** mapea solo los 4-5 tags posibles (`handoff_human`, `obj_precio`, etc.) con condiciones explícitas: "si `cuf_ai_action_0_tag` == 'handoff_human' → Add Tag handoff_human".

### 5.6 Maneja el handoff a humano (importante)

Crea un **Automation separado**:

1. ManyChat → Automation → + New → **"Handoff Human IG"**.
2. **Trigger:** "When tag is applied" → tag = `handoff_human`.
3. Acciones:
   - **Action: Send Notification** → al admin de ManyChat (email/app push). O **Send to Slack** via webhook si usas Slack.
   - **Action: Pause Automation** → fundamental, paraliza al bot Claude para ese contacto. La conversación queda libre para que un humano responda manualmente desde **Live Chat**.

---

## Parte 6 — Smoke test (5 min)

1. Desde otra cuenta de Instagram (o pídele a alguien), envía un DM a tu cuenta.
   - Ejemplo: "Hola, vi el libro de Lara en IG. Llevo años con ansiedad."
2. En ManyChat → **Live Chat → Conversations**, verás la conversación entrando en tiempo real.
3. En **Automation → Claude Setter IG → Statistics**, verás el flow ejecutándose.
4. En tu Instagram, el contacto debería recibir la respuesta de Claude en 5-8 segundos.
5. Continúa la conversación 5-6 turnos para validar memoria multi-turno.
6. Prueba un trigger de handoff: "Quiero hablar con Lara directamente" → debería:
   - Recibir un mensaje de derivación
   - Aparecer el tag `handoff_human` en el contacto
   - El segundo Automation (Handoff Human IG) debería pausar el bot

### Inspecciona el estado en la BD

```bash
railway run sqlite3 /data/setter.db
sqlite> .headers on
sqlite> .mode column
sqlite> SELECT id, first_name, entry_channel, funnel_stage, custom_facts FROM leads ORDER BY updated_at DESC LIMIT 5;
```

Verás `entry_channel=instagram` y `ig_username=<el handle>` dentro del JSON de `custom_facts`.

---

## Restricciones específicas de Instagram

### Ventana de 24h
Igual que WhatsApp: fuera de 24h desde el último mensaje del usuario, **solo puedes mandar mensajes con tags especiales** (Human Agent, Account Update, etc.) o usar plantillas pre-aprobadas. Dentro de 24h, texto libre permitido.

### Triggers de Instagram en ManyChat
Tu flow actual escucha "Direct Message" (DMs entrantes). Otros triggers útiles que puedes añadir después:
- **Comments on posts** → cuando alguien comenta tu post, ManyChat puede responderle por DM. (Buen captador de leads desde IG público a DM.)
- **Stories mentions** → cuando alguien te menciona en una story.
- **Story replies** → cuando alguien responde a tu story con un emoji o texto.
- **Live comments** → durante un Live.

Todos pueden usar el mismo flow con Claude detrás (solo cambia el trigger).

### Restricciones de contenido
Instagram Messaging API no soporta lo siguiente desde bots:
- **Audios** (ni recibir ni enviar — el bot puede enviar solo texto/imagen/cards).
- **Reacciones de mensaje** (no las captura ManyChat).
- **Mensajes efímeros / Vanish Mode** (excluidos).
- **Voice messages** (excluidos).

El backend ya emite `[HANDOFF: media_received]` si llega algo que no es texto, así que un humano lo agarra.

### Coste
- ManyChat: **gratis** para Instagram (hasta 1.000 contactos en el plan free). Pro ($15/mes) si quieres External Requests sin límite y más automation.
- Meta: **gratis** para mensajería IG sin tope para conversaciones de servicio.
- Anthropic Claude: **~$0.005-0.015** por conversación con caching.

---

## Troubleshooting

### "External Request returned non-200"

- **401**: secret mal configurado. Verifica `X-Webhook-Secret` header en el bloque.
- **400**: body malformado. Probablemente un `{{cuf_xxx}}` mal escrito. Revisa que cada variable de ManyChat aparezca correctamente en el preview del JSON.
- **500**: error interno. Logs en Railway → busca el stack trace.

### "External Request timed out"

ManyChat tiene timeout de 10s. Si Claude tarda más:
- Cambia a Haiku 4.5: en Railway, env var `CLAUDE_MODEL=claude-haiku-4-5`.
- O baja `max_tokens` editando `content/business.yaml` → `claude.max_tokens: 300`.

### "El bot manda los markers al usuario"

No debería pasar — el backend los elimina antes. Si pasa: revisa el regex en `app/services/marker_parser.py` o reporta con ejemplo. Test `test_webhook_does_not_include_markers_in_user_text` cubre esto.

### "Falla random con `entry_channel = NULL`"

Verifica que el JSON del External Request tenga literalmente `"entry_channel": "instagram"` y no esté escapado raro. Algunos parsers de ManyChat ponen comillas dobles automáticamente.

### "El bot responde dos veces el mismo mensaje"

Probablemente loopaste el flow. Verifica que el trigger es solo "Default Reply" sobre mensajes **entrantes**, no salientes. Como red de seguridad, el rate limiter del backend bloquea más de 8 msg/min por subscriber.

### "Mensajes desordenados"

Los 3 mensajes en `messages` array deben mandarse en orden. Si los ves desordenados, revisa que tienes los Send Message en serie (no en paralelo) en el flow de ManyChat.

---

## Cuando estés contento con IG, migrar a WhatsApp es trivial

Como el backend es agnóstico al canal:
1. Sigue [`whatsapp-setup.md`](whatsapp-setup.md) para conectar WhatsApp Business API.
2. Duplica el Automation IG en uno nuevo "Claude Setter WhatsApp".
3. Cambia el trigger a "Default Reply" del canal **WhatsApp**.
4. Cambia 2 líneas del body JSON:
   - `"ig_username"` → `"whatsapp_phone": "{{whatsapp_phone}}"`
   - `"entry_channel": "instagram"` → `"entry_channel": "whatsapp"`
5. Listo. Mismo backend atiende ambos canales en paralelo.

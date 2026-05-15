# Configurar el flow de ManyChat con External Request → Claude (WhatsApp)

> **¿Quieres empezar más rápido por Instagram?** Mira [`instagram-setup.md`](instagram-setup.md). El backend es el mismo, IG es gratis en ManyChat y no requiere número dedicado ni verificación de negocio.
>
> Esta guía se enfoca en **WhatsApp**. Para una referencia rápida del body JSON y mapping, ve [`manychat-flow-template.md`](manychat-flow-template.md).

Esta guía configura ManyChat para que **cada mensaje de WhatsApp** llame a nuestro backend (que ejecuta Claude) y use la respuesta para contestar al usuario.

## Prerrequisitos

- [ ] WhatsApp Business API conectado a ManyChat ([`whatsapp-setup.md`](whatsapp-setup.md)).
- [ ] Custom fields y tags creados (ver `whatsapp-setup.md` sección 4).
- [ ] Este backend desplegado en Railway (o equivalente). Necesitas la URL pública: `https://<app>.up.railway.app/webhook/manychat`.
- [ ] El `WEBHOOK_SECRET` configurado en Railway (mismo valor en `.env` local).

## Pasos

### 1. Crea un nuevo Automation

1. ManyChat → **Automation → + New Automation → Start from Scratch**.
2. Llámalo "Claude Setter WhatsApp" (o como prefieras).
3. **Trigger:** elige **"Default Reply"** sobre el canal **WhatsApp**. Esto significa: cuando llegue cualquier mensaje a tu número y no haya otro flow capturándolo, este trigger se dispara.

> Más adelante puedes añadir triggers más específicos (palabras clave para forzar entrar a humano, etc.).

### 2. Añade el bloque External Request

1. Después del trigger, click en el "+" → **Actions → External Request**.
2. Configura:

   - **Method:** `POST`
   - **URL:** `https://<tu-app>.up.railway.app/webhook/manychat`
   - **Headers:**
     - `Content-Type: application/json`
     - `X-Webhook-Secret: <el valor que pusiste en .env / Railway env vars>`
   - **Body (JSON):**

     ```json
     {
       "subscriber_id": "{{contact_id}}",
       "first_name": "{{first_name}}",
       "last_name": "{{last_name}}",
       "whatsapp_phone": "{{whatsapp_phone}}",
       "last_input_text": "{{last_input_text}}",
       "funnel_stage": "{{cuf_funnel_stage}}",
       "coupon_status": "{{cuf_coupon_status}}",
       "product_interest": "{{cuf_product_interest}}",
       "country": "{{cuf_country}}",
       "profile_axis": "{{cuf_profile_axis}}",
       "entry_channel": "whatsapp"
     }
     ```

     > ManyChat reemplaza los `{{...}}` con valores reales del subscriber antes de enviar.
     > Los `cuf_*` son los custom fields que creaste; ajusta los nombres si los pusiste distinto.

3. **Response Mapping:** ManyChat parsea la respuesta JSON. Necesitas mapear los campos:

   - **`content.messages[0].text`** → guárdalo en una variable temporal o úsalo directamente en el siguiente bloque.
   - **`content.messages[1].text`** y `content.messages[2].text` → idem (puede que solo haya 1).
   - **`content.actions`** → ManyChat puede ejecutar acciones automáticamente si las mapeas. Crea una lógica para iterar.

### 3. Envía los mensajes al usuario

Después del External Request, añade bloques **Send Message** condicionalmente (uno por cada chunk de la respuesta):

```
External Request
   ↓
Send Message (text = {{external_response.content.messages[0].text}})
   ↓
[Condition: ¿hay messages[1]?] → Send Message (text = messages[1].text)
   ↓
[Condition: ¿hay messages[2]?] → Send Message (text = messages[2].text)
```

> Si la respuesta solo tiene 1 mensaje, los otros bloques se saltan automáticamente cuando la condición es falsa.

### 4. Ejecuta las actions

Las `actions` en la respuesta son instrucciones para que ManyChat actualice el subscriber. Hay dos formas de manejarlas:

**Opción A — Iterar dinámicamente (avanzado):**
ManyChat permite iterar arrays con su feature de Smart Delay + Conditions, pero es complicado. Si ya tienes flow builder confianza, hazlo así.

**Opción B — Mapear acciones específicas (recomendado para empezar):**
Como el backend siempre devuelve las mismas categorías de acciones, puedes mapear directamente:

1. Después de los Send Messages, añade un bloque **Condition** que mire `external_response.content.actions[*].action`.
2. Por cada acción común, añade ramas:
   - Si actions contiene `add_tag` con `tag_name = "handoff_human"` → bloque **Add Tag: handoff_human**.
   - Para cada `set_field_value`, añade un bloque **Set Custom Field**:
     - `funnel_stage` ← `actions[?(@.field_name=='funnel_stage')].value`
     - `coupon_status` ← similar
     - `product_interest` ← similar
     - `country`, `profile_axis`, etc.

**Opción C — Side-channel (más simple, recomendada al final):**
Como esta lógica puede ponerse pesada en ManyChat, el backend ya actualiza la BD propia con TODO el estado. Para el funnel en ManyChat, basta con que mapees los 2-3 campos críticos (funnel_stage, coupon_status, handoff_human tag) y dejes el resto solo en nuestra BD. Las métricas detalladas se ven en `data/setter.db` o vía las queries de `docs/observability.md`.

### 5. Maneja el handoff a humano

Crea un flow separado **"Handoff Human"** que se dispare cuando el tag `handoff_human` se añade:

1. Trigger: **When tag is applied → handoff_human**.
2. Acción: notifica al equipo (email, Slack via webhook, o simplemente filtra la inbox por tag).
3. **Pausa la automatización** para ese subscriber (para que Claude no siga contestando): el bloque "Pause Automation" hace exactamente eso.

### 6. Prueba end-to-end

1. Desde tu teléfono, envía un WhatsApp al número conectado.
2. Verifica que ManyChat ejecuta el flow (puedes verlo en **Live Chat → Flow History**).
3. Verifica que el backend responde (logs en Railway).
4. Verifica que el subscriber recibe el mensaje generado por Claude en su WhatsApp.
5. Repite con frases que disparen handoff: "quiero hablar con Lara", "quiero un reembolso" → debe pausar la automatización y aplicar tag.

## Troubleshooting

### "External Request timed out"
ManyChat tiene 10s de timeout. Si el backend tarda más, falla. Revisa:
- Logs de Railway → ¿latencia del Anthropic >8s?
- Considera cambiar a Haiku 4.5 para pruebas: `CLAUDE_MODEL=claude-haiku-4-5` en env vars de Railway.

### "External Request returned non-200"
- 401 → secret mal configurado. Verifica `X-Webhook-Secret` en el header de ManyChat.
- 400 → payload malformado. Revisa el JSON body.
- 500 → error interno. Logs de Railway.

### "El bot responde mensajes raros / inventa precios"
- Edita `content/brief.md` con la info correcta y redeploy.
- Si el bot inventa testimonios → revisa que META_RULES tiene "Solo afirmar lo que esté en este documento" (debería).

### "Los markers aparecen en el mensaje al usuario"
No debería pasar — el backend los elimina antes de devolver. Si pasa: bug en el regex de `app/services/marker_parser.py`. Reporta con un ejemplo.

## Cuidado con bucles

Si por error el flow se vuelve a disparar sobre los mensajes que el propio bot envía, vas a generar un loop infinito. ManyChat normalmente no dispara "Default Reply" sobre mensajes salientes, pero verifica que el trigger es solo para mensajes **entrantes** del usuario.

El rate limit del backend (8 msg/min por defecto) sirve como red de seguridad.

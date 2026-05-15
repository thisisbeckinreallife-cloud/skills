# Plantilla del flow ManyChat — copy & paste

Referencia rápida del body JSON, headers, y mapping de respuesta del bloque External Request. Sirve igual para Instagram, WhatsApp, Messenger, Telegram o cualquier canal de ManyChat.

## Endpoint

```
POST https://<tu-app>.up.railway.app/webhook/manychat
```

Local dev:
```
POST http://localhost:8000/webhook/manychat
```

## Headers

| Header | Value |
|---|---|
| `Content-Type` | `application/json` |
| `X-Webhook-Secret` | `<tu WEBHOOK_SECRET de Railway/.env>` |

## Body JSON — Instagram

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

## Body JSON — WhatsApp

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

> Ajusta los `cuf_xxx` si nombraste los custom fields distinto. ManyChat permite arrastrar el field desde un selector para insertarlo correctamente — NO los tipees a mano si puedes evitarlo.

## Respuesta esperada del backend

```json
{
  "version": "v2",
  "content": {
    "messages": [
      {"type": "text", "text": "Hola Lucia, soy el asistente de Lara..."},
      {"type": "text", "text": "Cuéntame, ¿qué cosas has probado?"}
    ],
    "actions": [
      {"action": "set_field_value", "field_name": "funnel_stage", "value": "cold"},
      {"action": "set_field_value", "field_name": "profile_axis", "value": "racional"},
      {"action": "add_tag", "tag_name": "obj_precio"}
    ]
  }
}
```

- `messages`: 1-3 chunks de texto, en orden.
- `actions`: 0 o más acciones a ejecutar sobre el subscriber.

## Mapping mínimo para Response Mapping

Mapea estas variables de respuesta a custom fields temporales en ManyChat:

| Path en JSON respuesta | Custom field a crear/usar |
|---|---|
| `content.messages[0].text` | `cuf_ai_msg_1` |
| `content.messages[1].text` | `cuf_ai_msg_2` |
| `content.messages[2].text` | `cuf_ai_msg_3` |
| `content.actions[0].action` | `cuf_ai_action_0` |
| `content.actions[0].field_name` | `cuf_ai_action_0_field` |
| `content.actions[0].value` | `cuf_ai_action_0_value` |
| `content.actions[0].tag_name` | `cuf_ai_action_0_tag` |
| `content.actions[1].action` | `cuf_ai_action_1` |
| `content.actions[1].field_name` | `cuf_ai_action_1_field` |
| `content.actions[1].value` | `cuf_ai_action_1_value` |
| `content.actions[1].tag_name` | `cuf_ai_action_1_tag` |
| `content.actions[2].*` | similar, sufijo `_2` |
| `content.actions[3].*` | similar, sufijo `_3` |

(4 slots de actions es suficiente — el bot rara vez emite más por turno.)

## Bloques tras el External Request

```
[External Request]
   ↓
[Send Message] text = {{cuf_ai_msg_1}}
   ↓
[Condition] {{cuf_ai_msg_2}} not empty
   ├─ Yes → [Send Message] text = {{cuf_ai_msg_2}}
   ↓
[Condition] {{cuf_ai_msg_3}} not empty
   ├─ Yes → [Send Message] text = {{cuf_ai_msg_3}}
   ↓
[Apply Actions 0..3]   ← ver abajo
```

## Bloque para aplicar una action (repite para slots 0, 1, 2, 3)

```
[Condition] {{cuf_ai_action_N}} == "set_field_value"
   ├─ Yes → [Action: Set Custom Field]
   │         field = {{cuf_ai_action_N_field}}    ← dinámico
   │         value = {{cuf_ai_action_N_value}}    ← dinámico
   │
[Condition] {{cuf_ai_action_N}} == "add_tag"
   ├─ Yes → [Action: Add Tag]
   │         tag = {{cuf_ai_action_N_tag}}        ← dinámico (si ManyChat lo soporta)
```

### Si ManyChat NO soporta tags dinámicos en tu plan

Hardcodea las 6 condiciones por tag posible:

```
[Condition] {{cuf_ai_action_N_tag}} == "handoff_human"
   ├─ Yes → [Add Tag] handoff_human

[Condition] {{cuf_ai_action_N_tag}} == "obj_precio"
   ├─ Yes → [Add Tag] obj_precio

[Condition] {{cuf_ai_action_N_tag}} == "obj_tiempo"
   ├─ Yes → [Add Tag] obj_tiempo

[Condition] {{cuf_ai_action_N_tag}} == "obj_método"
   ├─ Yes → [Add Tag] obj_método

[Condition] {{cuf_ai_action_N_tag}} == "obj_momento"
   ├─ Yes → [Add Tag] obj_momento

[Condition] {{cuf_ai_action_N_tag}} == "obj_escepticismo"
   ├─ Yes → [Add Tag] obj_escepticismo

[Condition] {{cuf_ai_action_N_tag}} == "obj_otros"
   ├─ Yes → [Add Tag] obj_otros
```

## Flow secundario para handoff

Automation separada:

```
Trigger: When tag is applied → handoff_human
   ↓
[Action: Pause Automation]    ← deja el contacto libre para humano
   ↓
[Action: Send Email to Admin] o webhook a Slack/Discord
   ↓
[Send Message to contact]
   text = "Te he derivado con una persona del equipo. Te escribirán por aquí mismo en cuanto puedan."
```

## Custom fields que tu cuenta de ManyChat debe tener creados

Antes de armar el flow, ManyChat → Settings → Custom Fields → + New Custom Field, tipo Text, los siguientes:

**Estado del lead:**
- `funnel_stage`
- `coupon_status`
- `product_interest`
- `country`
- `profile_axis`
- `dolor_principal`
- `tiempo_terapia_previa`
- `libro_leido`
- `handoff_reason`

**Buffers temporales para la respuesta (sobreescriben en cada turno):**
- `cuf_ai_msg_1`, `cuf_ai_msg_2`, `cuf_ai_msg_3`
- `cuf_ai_action_0`, `cuf_ai_action_0_field`, `cuf_ai_action_0_value`, `cuf_ai_action_0_tag`
- `cuf_ai_action_1`, `cuf_ai_action_1_field`, `cuf_ai_action_1_value`, `cuf_ai_action_1_tag`
- `cuf_ai_action_2`, `cuf_ai_action_2_field`, `cuf_ai_action_2_value`, `cuf_ai_action_2_tag`
- `cuf_ai_action_3`, `cuf_ai_action_3_field`, `cuf_ai_action_3_value`, `cuf_ai_action_3_tag`

## Tags que tu cuenta de ManyChat debe tener creados

- `handoff_human` (la más crítica — dispara el flow secundario)
- `obj_precio`
- `obj_tiempo`
- `obj_método`
- `obj_momento`
- `obj_escepticismo`
- `obj_otros`

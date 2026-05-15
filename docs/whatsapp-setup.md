# Conectar WhatsApp Business API a ManyChat

Esta guía cubre la conexión de tu número de WhatsApp con ManyChat. **No requiere código** — todo el flujo se hace en la UI de ManyChat y Meta.

## Prerrequisitos

- [ ] Cuenta de **Meta Business Manager** (gratis, https://business.facebook.com).
- [ ] Cuenta de **ManyChat Pro** (~$15 USD/mes). El plan gratuito NO incluye WhatsApp ni External Requests.
- [ ] Un **número telefónico dedicado** que NO esté registrado en WhatsApp normal ni en la app WhatsApp Business. Si lo está, primero hay que borrar la cuenta desde la app antes de usarlo aquí.
- [ ] Acceso administrador a un **Facebook Business Manager** con un negocio creado (`Configuración → Información del negocio`).

## Pasos

### 1. Crea tu Business Manager (si no lo tienes)

1. Entra en https://business.facebook.com.
2. Crea un nuevo Business si no tienes uno (Nombre del negocio, email, etc.).
3. (Opcional pero recomendado) Inicia la **verificación del negocio**: Meta la exige a partir de ~50 conversaciones/día. Toma de horas a días. Necesitarás documentos legales del negocio.

### 2. Conecta WhatsApp en ManyChat

1. Entra a ManyChat → **Settings → Channels → WhatsApp**.
2. Click en **"Connect WhatsApp"**.
3. Se abre un flujo embebido de Meta dentro de ManyChat (no salta a otra página). Sigue los pasos:
   - **Iniciar sesión** con tu cuenta de Facebook (la admin de tu Business Manager).
   - **Seleccionar tu Business Manager** (o crear uno nuevo desde ahí).
   - **Crear o seleccionar una WhatsApp Business Account (WABA)** — esto es la "cuenta empresarial" dentro de la WhatsApp Business API. Si es nueva, dale un nombre (ej: "Inneraxis Institute").
   - **Agregar el número telefónico**. Meta envía un código SMS o llamada al número para verificarlo. Introdúcelo.
   - **Definir el display name** — el nombre que tus contactos verán en WhatsApp (ej: "Lara Lawn · Inneraxis"). Meta puede pedir cambios si infringe políticas.
4. Una vez verificado: ManyChat aparece con permisos para enviar y recibir mensajes en ese número.

### 3. Verifica la conexión

1. Desde tu propio teléfono, **envía un WhatsApp** al número conectado.
2. En ManyChat → **Audience → Contacts**, deberías ver que apareces como nuevo subscriber.
3. Si responde el flow por defecto, perfecto. Si no, revisa que el flow tenga un trigger por "default reply" o "keyword".

### 4. Prepara los custom fields necesarios

Antes de configurar el flow con el bot Claude, crea estos custom fields en ManyChat (Settings → Custom Fields):

| Nombre del field | Tipo | Descripción |
|---|---|---|
| `funnel_stage` | Text | Etapa actual del lead (cold, libro_owned, diagnostico_owned, etc.) |
| `coupon_status` | Text | Estado del cupón (never_emitted, active, expired, reactivated, used) |
| `product_interest` | Text | Producto de interés (libro1, libro2, diagnostico, shift, recode) |
| `country` | Text | País detectado (ES, MX, AR, CO, ...) |
| `profile_axis` | Text | Perfil del lead (racional, espiritual, mixto) |
| `dolor_principal` | Text | Dolor declarado (ansiedad, autosabotaje, ...) |
| `handoff_reason` | Text | Razón de derivación a humano si aplica |
| `tiempo_terapia_previa` | Text | Años de terapia previa si lo menciona |
| `libro_leido` | Text | Qué libro leyó (libro1, libro2, ninguno) |

Y estos tags:

- `handoff_human` — disparar notificación al equipo humano
- `obj_precio`, `obj_tiempo`, `obj_método`, `obj_momento`, `obj_escepticismo`, `obj_otros` — para reportes de objeciones

## Restricciones importantes (las maneja ManyChat por ti, pero conviene conocerlas)

### Ventana de 24 horas

Meta restringe el envío de mensajes libres a las 24h posteriores al último mensaje del usuario. Fuera de eso, solo puedes mandar **mensajes de plantilla** pre-aprobados por Meta.

- **Dentro de 24h:** Claude responde con texto libre (lo que genera nuestro backend) → sin restricción.
- **Fuera de 24h:** si quieres iniciar conversación (ej: re-enganche de leads dormidos), tienes que crear plantillas en ManyChat → Meta las aprueba en horas-días. Estas plantillas NO pasan por el backend Claude — son flows estáticos de ManyChat.

### Coste por conversación (Meta)

- Las primeras 1.000 conversaciones de servicio (iniciadas por el usuario) por mes son **gratis**.
- A partir de ahí, ~$0.005 - $0.10 USD por conversación según país.
- Conversaciones de marketing (iniciadas por el negocio con plantilla) son más caras.

### Calidad del número

Meta puntúa tu número de 1 a 3 según quejas/bloqueos. Si baja, restringen volumen. Recomendación: **no enviar mensajes masivos no solicitados** al inicio. Empieza con tu funnel real y deja que la calidad se construya.

## Siguiente paso

Una vez conectado WhatsApp, sigue con [`manychat-setup.md`](manychat-setup.md) para configurar el flow que llama a este backend.

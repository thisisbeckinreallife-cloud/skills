# INNER AXIS — Storyboard técnico + prompts Seedance 2.0

> Documento 4 de 4 · Biblia de producción para generar el trailer con Seedance 2.0
> 15 planos de guión → **19 clips a generar** (los montajes internos se generan como clips de un solo beat y se ensamblan en edición: los modelos de vídeo no ejecutan cortes duros dentro de una generación).
> Todos los prompts están listos para copiar/pegar. Los textos en pantalla NUNCA van en el prompt: se componen en postproducción.

---

## 0. Reglas globales de generación

**CHARACTER BIBLE — repetir VERBATIM en cada prompt donde aparezcan:**
- **WOMAN:** `a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater`
- **MAN:** `a man in his late 50s with short grey-flecked hair and weathered face, right arm amputated below the shoulder, wearing a worn navy-blue henley shirt`

**Reglas duras:**
1. **Un solo beat de acción por clip.** Nunca pedir cortes, jump cuts ni match cuts dentro de una generación: se ensamblan en edición.
2. **Generar a duración nativa de Seedance (5–8s)** y recortar al slot en edición — más frames utilizables, mejor física.
3. **Cero texto renderizado** en el vídeo (dígitos incluidos). Todo overlay, rótulo, cubierta y CTA va en postproducción. `text, captions, watermark, logo` siempre en el negative prompt.
4. **Composición dual 9:16/16:9:** sujeto y acción en el tercio central vertical del máster 16:9 (`subject centered in frame`); el recorte vertical no pierde información.
5. **Continuidad por condicionamiento:** cuando un plano clona a otro (2→3, 1→11, 6→13, 7A→7B), usar el frame de referencia / first-frame conditioning del plano madre y cambiar solo lo que se indica.
6. **Progresión de color inviolable:** planos 1–8 fríos desaturados (gris acero, azul, verde fluorescente) — cero dorado; el dorado nace en el plano 9, es pleno del 10 al 15.
7. **Luz cálida siempre desde la IZQUIERDA del encuadre** en los planos 9–13 (continuidad direccional del "amanecer").

**Mapa de montaje (19 clips → 15 planos):**

| Plano | Clips | Ensamblaje |
|---|---|---|
| 1 | C1 | directo |
| 2 | C2 | recortar a 2.6s |
| 3 | C3a·C3b·C3c | 3 jump cuts en edición (~0.85s cada uno) |
| 4 | C4a·C4b·C4c·C4d | 6 beats: C4a / C4d+«3» / C4b / C4d+«5» / C4c / C4d+«8» (dígitos en post) |
| 5 | C5 | directo |
| 6 | C6 | directo |
| 7 | C7a·C7b | match cut en edición en t=21.6 |
| 8 | C1 (reuso) + C8 | raccord de gesto en edición: ~0.8s del C1 + corte al C8 |
| 9–15 | C9…C15 | directos |

---

## PLANO 1 · 0.0–3.0 · «El puño» — HOOK

| Campo | Valor |
|---|---|
| Tipo | Macro extremo (mano sobre muslo), rodado como reflejo en vidrio oscuro |
| Cámara | Bloqueada en trípode, cero movimiento; arranque en fotograma 0 con imagen plena, sin fundido |
| Óptica | 100mm macro, f/2.8, distancia mínima de enfoque |
| Luz | Ventana gris-azulada lateral única, dura y fría; fondo negro puro; leve veladura especular del vidrio |
| Paleta | Frío desaturado: gris-azul acero, negros aplastados. Cero dorados |
| Dual 9:16/16:9 | Puño en el tercio central exacto; negativo lateral negro sin información — el recorte vertical no pierde nada |
| Acción (1 beat) | La mano derecha de ella, sobre el muslo, se cierra lentamente en puño: nudillos blancos, uñas en la palma, temblor mínimo sostenido |

**SEEDANCE PROMPT (C1):**
```
Extreme macro close-up, locked-off tripod shot with critical razor-sharp focus, opening directly on the image with no fade-in. The right hand of a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, rests on her thigh over the chunky grey knit fabric and slowly curls into a tight fist: knuckles blanch white, fingernails dig into the palm, a barely perceptible sustained tremor runs through the fingers. The entire image is captured as a reflection in a dark glass pane, extremely subtle, with a faint specular sheen and slight darkening at the frame edges. Dark silent room, a single hard grey-blue window light raking from one side, pure black featureless background. Cold desaturated blue-grey grade, crushed blacks, no warm tones. Mood of silent clinical tension. Subject centered in frame, all action confined to the central vertical third, black negative space on both sides. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, typography, extra fingers, six fingers, deformed hands, warped knuckles, jewelry, rings, nail polish, warm golden tones, orange grade, oversaturated colors, fade from black, black frames, camera shake, motion blur, face, cartoon, CGI look`

**CONTINUIDAD:** Plano semilla del motivo espejo (reflejo en vidrio: imperceptible aquí, se revela en el 11/13). El gesto del puño es el leitmotiv: reaparece en C3 (regazo), C4b (barandilla) y C8 (match cut al hombre). Mano DERECHA, jersey gris de la bible: fijar para todos los raccords. **Este clip se REUTILIZA como beat 1 del plano 8.** Overlay entra antes del segundo 1 (post). SFX: crujido de nudillos, sub-golpe, sin música.

---

## PLANO 2 · 3.0–5.6 · «La pregunta» — ESPEJO

| Campo | Valor |
|---|---|
| Tipo | Plano medio frontal fijo (butaca de consulta), simétrico |
| Cámara | Bloqueada, altura de ojos de persona sentada. Encuadre matemáticamente centrado — se replica en C3 |
| Óptica | 35mm, f/2.0 |
| Luz | Tarde gris por persiana veneciana: lamas de sombra suaves, contraste bajo |
| Paleta | Grises neutros, azul acero apagado, beige desaturado; piel real sin maquillar |
| Dual | Butaca y mujer en el eje vertical exacto; la simetría frontal sobrevive intacta al 9:16 |
| Acción (1 beat) | Retuerce un pañuelo, levanta la mirada, pronuncia una pregunta corta y frágil (labios legibles para lip-sync en post), contiene la respiración |

**SEEDANCE PROMPT (C2)** — *generar a 6–8s y recortar a 2.6s en edición (la acción completa necesita aire):*
```
Static frontal medium shot, locked-off camera at seated eye level, perfectly symmetrical composition. A woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, sits in a worn upholstered therapy armchair placed dead center in frame, twisting a crumpled paper tissue between her hands; she lifts her gaze toward the unseen therapist just off-lens, speaks a short fragile question with clearly visible lip movement, then holds her breath. Quiet psychotherapy office: out-of-focus bookshelves behind her, a small side table with a box of tissues. Grey afternoon light through venetian blinds, soft slatted shadows across the wall and her face, low contrast. Cold desaturated grade, muted greys and steel blue, unretouched natural skin. Mood of exhausted hope. Subject and armchair centered in frame, composition safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, typography, therapist visible, second person in frame, warm golden light, oversaturated colors, smile, makeup glamour look, camera movement, handheld shake, deformed hands, extra fingers, cartoon, CGI look`

**CONTINUIDAD:** Setup madre del loop de la butaca: encuadre, butaca, luz y postura clonables en C3a-c (usar frame de este clip como referencia). Jersey gris de la bible = primer eslabón del time-lapse. Diálogo diegético: el clip aporta lip-sync; el audio de voz frágil se graba en post. A los 3.5s del máster nace subliminal la alarma electrónica. Overlay como subtítulo documental (post).

---

## PLANO 3 · 5.6–8.2 · «El loop» — ESPEJO
### ⚠️ Se genera como TRES clips de un solo beat (C3a, C3b, C3c); los jump cuts se hacen en edición

| Campo | Valor |
|---|---|
| Tipo | Clon exacto del plano 2 × 3 estaciones |
| Cámara | Bloqueada, encuadre clonado del C2 (first-frame conditioning con el frame del C2) |
| Óptica | 35mm, f/2.0, idéntico al C2 |
| Dual | Clon del plano 2; todo el cambio (ropa, luz) ocurre dentro del tercio central |
| Montaje | 3 jump cuts duros de ~0.85s en edición. La postura es idéntica al milímetro; solo cambian ropa y luz de ventana |

**PROMPT BASE (usar para los tres, cambiando solo las líneas marcadas):**
```
Static frontal medium shot, locked-off camera at seated eye level, perfectly symmetrical composition, exact same framing as the reference frame. A woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, [WARDROBE], sits motionless in the same worn upholstered therapy armchair dead center in frame, back against the backrest, gaze lowered, her closed fist resting still on her lap; she holds the pose with only the faintest natural breathing movement. Quiet psychotherapy office, out-of-focus bookshelves, box of tissues on the side table. [WINDOW LIGHT]. Cold desaturated grade, muted greys and steel blue. Mood: time passes, she does not. Subject and armchair centered in frame, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
- **C3a:** `[WARDROBE]` = `wearing an oversized soft grey knit sweater` · `[WINDOW LIGHT]` = `Flat grey winter light through the venetian blinds, dim and shadowless`
- **C3b:** `[WARDROBE]` = `wearing a beige trench coat` · `[WINDOW LIGHT]` = `Harsh white spring glare through the venetian blinds, hard slatted shadows`
- **C3c:** `[WARDROBE]` = `wearing a plain light t-shirt` · `[WINDOW LIGHT]` = `Dim brown autumn dusk light through the venetian blinds, heavy and low`

**NEGATIVE (los tres):** `text, captions, watermark, logo, subtitles, typography, camera movement, reframing, morphing transition, cross dissolve, warm golden light, therapist visible, second person, smile, posture change, open hands, deformed hands, extra fingers, oversaturated colors, cartoon, CGI look`

**CONTINUIDAD:** **EXCEPCIÓN APROBADA A LA BIBLE (time-lapse de vestuario):** C3b y C3c no visten el jersey gris — es deliberado; que ningún QA lo "repare". C3a debe replicar el jersey exacto del C2 vía frame de referencia. Puño en el regazo = leitmotiv del plano 1. Audio en post: voz masculina en off, neutra y cansada; tic de reloj + clic de obturador por corte; alarma en tinnitus. Micro-overlay final (post): «Otra semana. Otra butaca.»

---

## PLANO 4 · 8.2–12.6 · «Ocho pisos» — ESPEJO
### ⚠️ Se genera como CUATRO clips de un solo beat (C4a–C4d); el montaje de 6 beats y los dígitos 3·5·8 se hacen en edición

| Campo | Valor |
|---|---|
| Localización | Escalera de edificio antiguo europeo: piedra gastada, yeso desconchado, fluorescentes verdosos parpadeantes. **⚠️ Este edificio se REUTILIZA en el plano 12** — conservar seed/referencias |
| Paleta | Frío desaturado con dominante verde de fluorescente; el interior del ascensor un grado más luminoso pero igual de frío |
| Dual | Escalera = formato naturalmente vertical; el ascensor centrado en el eje cuando ella lo cruza |
| Montaje (6 beats en edición) | C4a (subida) → C4d+«3» → C4b (barandilla) → C4d+«5» → C4c (pasa de largo el ascensor) → C4d+«8» · Los dígitos se componen en POST sobre el plate de pared (tipografía pintada-a-mano envejecida), nunca se piden al generador |

**C4a — subida al hombro** *(generar 5s, usar ~1.2s):*
```
Handheld camera following close behind the back of a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, climbing worn stone stairs of an old European apartment stairwell with visible physical effort, one hand pushing on her thigh, natural handheld breathing in the camera movement. Flickering greenish fluorescent tubes, grimy chipped plaster walls, cold desaturated grade with a sickly green cast. Mood of compulsive avoidance. Subject centered in frame, stairwell composed vertically, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**C4b — mano en la barandilla** *(generar 5s, usar ~0.7s):*
```
Static close-up insert of the right hand of a woman gripping a worn metal stair handrail and tightening into a fist, knuckles whitening, sleeve of an oversized soft grey knit sweater visible at the wrist. Old European stairwell, flickering greenish fluorescent light, chipped plaster background out of focus. Cold desaturated grade with a green cast. Hand centered in frame, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**C4c — pasa de largo el ascensor** *(generar 5s, usar ~1.2s):*
```
Static medium shot in an old European stairwell landing: an open vintage elevator with a brightly lit cabin waits with its scissor-gate door open, centered in frame; a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, walks straight past the open elevator without turning her head a single degree, continuing toward the stairs. The elevator interior glows brighter than the landing but in the same cold tones. Flickering greenish fluorescent tubes, chipped plaster, cold desaturated grade with a green cast. Mood of compulsive avoidance. Elevator on the exact center axis, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**C4d — plate de pared para los dígitos** *(generar 5s; se usa 3 veces con reencuadres leves; dígitos en post):*
```
Static insert shot of a bare chipped plaster wall in an old European stairwell, greenish flickering fluorescent light raking across the cracked paint and water stains, subtle texture detail, nothing else in frame. Cold desaturated grade with a sickly green cast. Wall texture centered, flat frontal perspective, safe for vertical crop. cinematic, 35mm film grain, photorealistic
```
**NEGATIVE (los cuatro):** `text, captions, watermark, logo, subtitles, typography, numbers, digits, signage, warm golden light, sunlight, other people, her face in frontal view, deformed hands, extra fingers, smooth gimbal movement, drone shot, oversaturated colors, cartoon, CGI look`

**CONTINUIDAD:** Mismo jersey gris; el puño de C4b = leitmotiv del plano 1. Los dígitos «3», «5», «8» se componen en post sobre C4d (mismo plate, reencuadre y flip sutiles para que no cante), estilo pintura a mano envejecida. Audio: pasos y respiración como percusión; drone grave; ding lejano del ascensor (~11s) que ella ignora — ese ding se resignifica en el plano 12. Sincronizar los 6 beats con el dip musical 8–14s.

---

## PLANO 5 · 12.6–16.2 · «El metro» — ESPEJO

| Campo | Valor |
|---|---|
| Tipo | Plano medio-largo frontal en andén, multitud en step-printing |
| Cámara | Dolly-in lentísimo y recto (de medio-largo a medio), sin balanceo |
| Óptica | 50mm, f/2.8; ella en foco absoluto, multitud arrastrada |
| Luz | Fluorescentes fríos de andén, cenital dura; azulejos reflectantes; destello del tren al fondo |
| Paleta | Azules fríos y cian desaturados, blancos quemados; multitud fantasmal en trazos grises |
| Dual | Ella en el centro geométrico exacto, flujo simétrico a ambos lados — el plano más a prueba de recorte del bloque |
| Acción (1 beat) | Ella inmóvil y nítida; la multitud fluye como estelas fantasmales a su alrededor |

**SEEDANCE PROMPT (C5):**
```
Slow straight dolly push-in at chest height, from medium-long to medium shot. A woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, stands perfectly still and pin-sharp in the exact geometric center of a crowded metro platform at 8 AM rush hour, staring fixedly past the camera; all around her the commuter crowd streams by rendered as step-printed ghostly motion blur, smeared translucent trails of bodies flowing symmetrically left and right while she alone remains frozen and in perfect focus. Underground station: reflective tiled walls, hard cold overhead fluorescent strip lights, the blur of an arriving train in the far background. Cold desaturated grade, steel blue and cyan, blown fluorescent whites. Mood of isolation in the middle of the crowd. Subject centered in frame, no readable faces in the crowd, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, typography, motion blur on the woman, her body blurred, readable faces in crowd, crowd looking at camera, warm golden light, sunlight, empty platform, oversaturated colors, handheld shake, deformed bodies, extra limbs, cartoon, CGI look`

**CONTINUIDAD:** CRÍTICO: ella nítida, multitud borrosa — si Seedance invierte el efecto, regenerar; es el significado del plano («aislamiento en mitad de la multitud», prólogo verbatim). VO sincroniza «Entendiéndote cada vez mejor» con el inicio del dolly y «cambiando cada vez menos» con la llegada al plano medio.

---

## PLANO 6 · 16.2–19.6 · «El veredicto» — VERDAD

| Campo | Valor |
|---|---|
| Tipo | Primer plano frontal — su reflejo en el espejo del baño (mirada a cámara) |
| Cámara | Bloqueada, cero movimiento: el plano es una sentencia y no parpadea |
| Óptica | **85mm, f/2.0** — foco en los ojos. **⚠️ Misma óptica que el plano 13: se generan como PAREJA** |
| Luz | Cenital dura directa (única fuente): sombras profundas en cuencas, piel real con poro |
| Paleta | Gris clínico pálido, el punto más desaturado de la pieza; negros densos |
| Dual | Rostro centrado, ojos en la línea del tercio superior — el encuadre más robusto para ambos formatos |
| Acción (1 beat) | Mirada fija sin parpadeo; una única contracción lenta de la mandíbula (masetero visible) |

**SEEDANCE PROMPT (C6):**
```
Static frontal close-up, locked-off camera, framed as a reflection in a bathroom mirror, the subject looking directly into the lens. A woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, stares at her own reflection with a fixed unblinking gaze; her only movement in the entire shot is a single slow clench of the jaw, the masseter muscle visibly tightening under the skin. Bare unretouched skin with real pores and texture, no makeup. Small tiled bathroom, one hard overhead light directly above her carving deep shadows into the eye sockets and under the cheekbones, the mirror's edge faintly visible at the extreme borders of frame. Coldest desaturated grade of the sequence, clinical pale grey, dense blacks. Mood of a verdict being accepted. Face centered in frame, eyes on the upper-third line, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, typography, makeup, glamour retouching, smooth airbrushed skin, smile, tears, blinking, head movement, camera movement, warm golden light, soft beauty lighting, oversaturated colors, asymmetric framing, cartoon, CGI look`

**CONTINUIDAD:** Segundo eslabón del motivo espejo: aquí el espejo aún devuelve el problema. **Guardar el frame final como referencia obligatoria del plano 13** (mismo encuadre, misma óptica 85mm; solo cambian expresión y luz). Audio: todo se retira 0.5s antes de la VO.

---

## PLANO 7 · 19.6–24.0 · «Sabana / Neón» — VERDAD
### ⚠️ Se genera como DOS clips (C7a, C7b); el match cut se hace en edición en t=21.6

| Campo | Valor |
|---|---|
| Tipo | Gran plano general de silueta de espaldas — díptico |
| Cámara | Trípode bloqueado en ambos; encuadre matemáticamente idéntico (condicionar C7b con el último frame de C7a) |
| Óptica | 35mm, f/5.6 en ambos — misma escala de silueta o el match cut muere |
| Dual | Silueta clavada en el centro del tercio central en AMBOS; en 9:16 domina la figura, en 16:9 se despliegan los horizontes |

**C7a — sabana** *(generar 5s, usar 2.0s):*
```
Wide static tripod shot. An open savanna at first pre-dawn light, tall dry grass rippling in the wind across a vast flat horizon, and the silhouette of a woman in her mid-30s with shoulder-length dark brown hair, wearing an oversized soft grey knit sweater, seen from behind, perfectly still, centered in frame with generous headroom; only the grass moves against her legs, she never moves. Muted desaturated pale pre-dawn light, no golden warmth, grey-brown dry grass tones. Mood of stillness before an ancient horizon. Silhouette locked to the exact center of the vertical third, safe for vertical crop. cinematic, 35mm film grain, photorealistic
```
**C7b — cruce urbano** *(condicionar con el último frame de C7a: misma silueta, escala y posición; generar 5s, usar 2.4s):*
```
Wide static tripod shot, identical framing, scale and silhouette position as the reference frame. The same woman in her mid-30s with shoulder-length dark brown hair, wearing an oversized soft grey knit sweater, seen from behind, motionless in the middle of a rain-slick urban intersection at night, centered in frame with the same headroom; cyan and magenta neon signs and giant glowing screens, long-exposure light trails of traffic streaking past on both sides of her still body, rain glittering on wet asphalt; only the world moves, she never does. Cold desaturated grade, electric cyan and magenta over wet black. Mood: the same body in the wrong world. Silhouette locked to the exact center of the vertical third, safe for vertical crop. cinematic, 35mm film grain, photorealistic
```
**NEGATIVE (ambos):** `text, captions, watermark, logo, subtitles, typography, morphing transition, cross dissolve, silhouette changing size or position, golden hour warm light, sunrise glow, animals, other people close to her, her face visible, umbrella, camera movement, oversaturated colors, cartoon, CGI look`

**CONTINUIDAD:** El match cut se ejecuta SIEMPRE en edición (nunca dentro de la generación: produciría un morph). Jersey gris legible a contraluz en ambas siluetas. Audio: viento y aire en C7a con la alarma aún sonando (no pertenece a ese paisaje y se nota); DROP al corte — claxon, lluvia, neón; la alarma alcanza su MÁXIMO absoluto.

---

## PLANO 8 · 24.0–28.4 · «El brazo fantasma» — GIRO
### ⚠️ Se genera UN clip (C8: el hombre); el beat inicial (~0.8s del puño de ella) REUTILIZA el clip C1 — raccord en edición

| Campo | Valor |
|---|---|
| Tipo | Plano medio frontal del hombre al borde de la cama |
| Cámara | Bloqueada a la altura de su pecho — sobriedad de testimonio, ni un adorno |
| Óptica | 40mm, f/2.8 |
| Luz | Azul frío de primer amanecer por cortina fina — baja, direccional, digna; sin relleno |
| Paleta | Azul amanecer profundo, sombras densas azuladas; el navy del henley casi negro |
| Dual | Hombre centrado, cabeza en tercio superior, cama simétrica — retrato frontal robusto |
| Acción (1 beat) | Su mano IZQUIERDA completa el mismo cierre de puño sobre la rodilla, lento; la manga DERECHA vacía, doblada y prendida al hombro; respira lento, mirada baja, digno |

**SEEDANCE PROMPT (C8)** *(generar 6s, usar 3.6s):*
```
Static frontal medium shot, camera locked at chest height. A man in his late 50s with short grey-flecked hair and weathered face, right arm amputated below the shoulder, wearing a worn navy-blue henley shirt, sits upright and dignified on the edge of a neatly made bed; the empty right sleeve of his shirt is folded and pinned flat against his shoulder; his left hand rests on his knee and slowly closes into a tight fist, fingernails pressing toward the palm, while he breathes slowly with lowered eyes, calm. Sparse austere bedroom at first light, cold blue dawn glow through a thin curtain, low directional light, no fill. Cold desaturated grade, deep blue shadows, muted whites. Documentary sobriety, testimony not spectacle. Subject centered in frame, head in the upper third, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, typography, visible right arm, prosthetic arm, two hands, gore, stump exposed, tears, crying, pity framing, dramatic music video lighting, warm golden light, camera movement, deformed hands, extra fingers, oversaturated colors, cartoon, CGI look`

**CONTINUIDAD:** La bible es autoritativa: brazo DERECHO amputado → manga derecha vacía, puño IZQUIERDO (el guión ES ya está alineado). Raccord de gesto en edición: ~0.8s del C1 (puño de ella cerrándose) → corte a mitad de gesto → C8. **Fijar seed/frame del MAN: se reutiliza en los planos 9 y 10.** Micro-rótulo en post: «Caso real — V. S. Ramachandran, años 90». Audio: corte a casi-silencio brutal.

---

## PLANO 9 · 28.4–32.4 · «La caja de espejos» — GIRO

| Campo | Valor |
|---|---|
| Tipo | Cenital sobre mesa: la caja de espejos de Ramachandran |
| Cámara | Push-in lento y suave desde cenital, sin vibración |
| Óptica | 35mm equivalente, f/2.8 |
| Luz | **Primera luz cálida de la pieza**: lateral baja desde la IZQUIERDA, amanecer rasante sobre la madera; el gris residual se disuelve durante el plano |
| Paleta | Transición dentro del plano: gris-azul → ámbar suave en altas luces |
| Dual | Caja y brazo en el tercio central; la simetría especular es vertical — el 9:16 conserva íntegra la figura |
| Acción (1 beat) | El brazo izquierdo sano entra despacio en la caja; el reflejo completa el ausente; el encuadre queda simétrico, entero por primera vez |

**SEEDANCE PROMPT (C9):**
```
Top-down overhead shot with a very slow gentle push-in. A wooden Ramachandran mirror therapy box centered on a plain oak table. The healthy left hand and forearm of a man in his late 50s with short grey-flecked hair and weathered face, right arm amputated below the shoulder, wearing a worn navy-blue henley shirt, slides slowly and deliberately into the mirror box; the central mirror reflects the arm so the reflection visually completes the missing right arm, making the composition perfectly symmetrical and whole for the first time. Warm low lateral morning light sweeps in from frame left like a sunrise across the wooden table, dissolving a residual cold grey ambience. Grade shifts from desaturated cool blue-grey shadows into soft warm amber highlights during the shot. Mood of quiet, private revelation. Subject and mirror box centered in frame within the central vertical third, generous symmetrical margins. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, second real right arm, extra fingers, deformed hands, fused fingers, cartoon, CGI look, harsh contrast, camera shake, fast motion, morphing`

**CONTINUIDAD:** **El MAN es el mismo del plano 8** — condicionar identidad con el seed/frame del C8 (manga navy idéntica). Overlay «El ángulo exacto.» en post. La dirección de luz cálida (izquierda) se mantiene en 10–13. Audio: primera nota de piano; la alarma suena por última vez.

---

## PLANO 10 · 32.4–35.0 · «La apertura» — GIRO (el drop)

| Campo | Valor |
|---|---|
| Tipo | Macro extremo del espejo de la caja: solo la mano reflejada |
| Cámara | Bloqueada con push-in casi imperceptible |
| Óptica | 100mm macro, f/2.8, foco en los nudillos del reflejo |
| Luz | Vira a dorado pleno durante la apertura: key cálida izquierda, bloom suave en el borde del espejo |
| Paleta | Dorado pleno: ámbar y miel; saturación contenida, nada de teal-orange comercial |
| Dual | Mano reflejada en el centro geométrico; el 9:16 pierde solo negativo cálido |
| Acción (1 beat — el más importante del trailer) | Dentro del espejo, el puño se abre muy despacio, dedo a dedo, física natural de tendones, hasta la palma extendida. La apertura se completa al ~70% del clip para dejar aire de contemplación |

**SEEDANCE PROMPT (C10):**
```
Extreme macro shot, locked-off camera with an almost imperceptible slow push-in toward a mirror surface. Seen only as a reflection inside the mirror of a wooden Ramachandran mirror therapy box: the clenched fist of a man in his late 50s with short grey-flecked hair and weathered face, right arm amputated below the shoulder, wearing a worn navy-blue henley shirt, opens very slowly, finger by finger, with natural tendon physics, until the palm lies fully extended and relaxed. Nothing else in frame but the mirror edge and the reflected hand. During the opening, the light blooms into full warm golden tones: amber key light from frame left, soft halo on the mirror edge, honey highlights, warm brown shadows. Mood of enormous quiet release. Hand perfectly centered in frame within the central vertical third. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, extra fingers, six fingers, deformed hands, fused fingers, fast motion, jerky movement, second hand, face, cartoon, CGI look, cold blue light, camera shake`

**CONTINUIDAD:** SIN texto ni VO: 2.6s de puro sound-design. En el fotograma en que el meñique termina de abrirse (~t=34.2s del máster): **LA ALARMA SE APAGA** — marcar ese fotograma para el editor. Mano y manga navy coinciden con C9. El plano 11 muestra el ESTADO resultante en la mano de ella (palma abierta en reposo): el eco con este plano es de encuadre y óptica, no de movimiento.

---

## PLANO 11 · 35.0–39.0 · «El payoff» — GIRO (tesis)

| Campo | Valor |
|---|---|
| Tipo | Macro extremo — RACCORD EXACTO con el plano 1: mano de mujer sobre el muslo, **también rodado como reflejo en el mismo vidrio oscuro** |
| Cámara | Estática absoluta, idéntica al C1 (mismo encuadre, altura y distancia; condicionar con frame del C1) |
| Óptica | 100mm macro, f/2.8 — réplica exacta del C1 |
| Luz | Cálida de tarde por ventana, lateral IZQUIERDA, suave y envolvente donde en el C1 había gris frío |
| Paleta | Dorado tarde: ámbar suave; el gris del jersey ahora lee cálido; cero azul |
| Dual | Mano centrada en el eje exacto, como el C1 |
| Acción (1 beat) | La mano descansa ABIERTA sobre el muslo — donde en el C1 era un puño — quieta; solo una micro-relajación final: los dedos se asientan un milímetro |

**SEEDANCE PROMPT (C11):**
```
Extreme macro shot, completely static camera, 100mm macro lens look, identical framing to the reference frame. The right hand of a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, rests fully open and still on her thigh over the grey knit fabric, palm relaxed, fingers gently settled. The only motion is a final micro-relaxation: the fingers soften one millimeter deeper into rest as tension leaves the hand. The entire image is captured as a reflection in a dark glass pane, extremely subtle, with a faint specular sheen and slight darkening at the frame edges, matching the reference. Warm late-afternoon window light from frame left wraps the knit fabric in soft amber; honey highlights on the knuckles, open warm brown shadows, no blue tones anywhere. Mood of quiet resolution, stillness that finally holds. Hand centered in frame within the central vertical third. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, extra fingers, six fingers, deformed hands, clenched fist, fast motion, face, jewelry, nail polish, cold grey light, camera shake, morphing`

**CONTINUIDAD:** RACCORD CRÍTICO con el C1: ambos son reflejos en el mismo vidrio oscuro (misma veladura especular y oscurecimiento de bordes) — así la geometría especular y la textura casan y el raccord es invisible; solo cambian puño→palma y gris→dorado. Si la veladura difiere entre generaciones, igualar en post con el C1 como referencia de grade. Overlay en post: «No por comprensión. Por reconfiguración.» VO: dos martillos con un beat de aire.

---

## PLANO 12 · 39.0–43.8 · «El ascensor» — GIRO (beneficio)
### ⚠️ MISMO edificio y ascensor del plano 4 (C4c), ahora en luz dorada — condicionar con frame del C4c

| Campo | Valor |
|---|---|
| Tipo | Plano medio frontal simétrico: el ascensor antiguo como espejo vertical dorado |
| Cámara | Estática frontal, eje perpendicular a las puertas |
| Óptica | 40mm, f/2.8 — líneas verticales perfectas |
| Luz | Sol de mañana dorado entrando por la ventana del rellano + luz cálida interior de la cabina; los fluorescentes verdosos APAGADOS |
| Paleta | El mismo rellano antiguo (yeso desconchado, metal envejecido) ahora respira cálido: ámbar, miel, sombras marrones abiertas |
| Dual | Simetría axial total: la junta/puerta del ascensor es el eje vertical y ella está clavada en él |
| Acción (beat encadenado con física clara) | La puerta del viejo ascensor se abre revelando la cabina iluminada cálida y su reflejo entero y en calma en el espejo interior de la cabina; los hombros bajan dos centímetros con una exhalación; tres pasos serenos; entra; la puerta se cierra. **El ascensor que evitaba es SU caja de espejos** |

**SEEDANCE PROMPT (C12)** *(generar 8s, usar 4.8s; si el encadenado falla, partir en 12A apertura+exhalación / 12B entrada+cierre condicionado con último frame):*
```
Medium frontal symmetrical shot, static camera perpendicular to the doors of a vintage elevator in the landing of an old European apartment stairwell — the same aged building with chipped plaster walls and worn stone floor, but now bathed in warm golden morning sunlight from a landing window, the greenish fluorescents switched off. The elevator door slides open smoothly, spilling warm golden light from the cabin and revealing, in the cabin's interior mirror, the whole calm reflection of a woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, standing perfectly centered; her shoulders visibly drop two centimeters as she exhales, then she walks three unhurried steps forward into the elevator, and the door closes. Warm amber grade over the old plaster and aged metal, honey highlights, deep warm shadows, no cold tones, no green cast. Mood of quiet self-possession, a threshold finally crossed without fear. Subject locked on the exact vertical center axis, all action within the central vertical third, safe for vertical crop. cinematic, shallow depth of field, 35mm film grain, photorealistic
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, elevator button text, signage, numbers, extra people, modern luxury lobby, brushed gold designer doors, distorted reflection, warped face, deformed hands, hurried movement, cold fluorescent light, green cast, camera shake, morphing`

**CONTINUIDAD:** Payoff de la escalera: debe leerse como EL MISMO ascensor del plano 4 (condicionar con frame del C4c; misma arquitectura, mismas puertas) — solo cambia la luz: fluorescente verdoso → sol dorado. Overlay en post: «Un cambio que por fin se sostiene.» SFX: el ding —antes lejano y apagado— ahora cercano, afinado, consonante; el latido desaparece de la mezcla.

---

## PLANO 13 · 43.8–47.4 · «Otra cara» — REVELACIÓN

| Campo | Valor |
|---|---|
| Tipo | Primer plano frontal en el espejo del baño — RACCORD con el plano 6 |
| Cámara | Estática, encuadre clonado del C6 (condicionar con el frame final del C6) |
| Óptica | **85mm, f/2.0 — LA MISMA del plano 6** (óptica unificada para que el raccord sea clonable) |
| Luz | Donde había cenital dura fría, ahora lateral cálida IZQUIERDA, suave; leve rebote dorado del lavabo |
| Paleta | Dorado íntimo: piel oliva con subtono miel, penumbra cálida |
| Dual | Rostro en el centro geométrico, ojos en el tercio superior — crop 9:16 nativo |
| Acción (1 beat) | Sostiene la mirada a cámara: cara descansada, mandíbula suelta, fatiga suavizada; un parpadeo lento y sereno. No sonríe: está en paz (más creíble y más del tono del libro) |

**SEEDANCE PROMPT (C13):**
```
Static frontal close-up, locked-off camera, 85mm lens look, framed as a bathroom mirror reflection with identical framing to the reference frame. A woman in her mid-30s with shoulder-length dark brown hair, olive skin, subtle under-eye fatigue, wearing an oversized soft grey knit sweater, seen reflected in the same simple bathroom mirror, holds a steady calm gaze directly into the lens; her face is rested, jaw fully relaxed, the fatigue under her eyes softened; she gives one slow serene blink and continues holding the gaze. No smile, only quiet peace. Warm lateral golden light from frame left models her face gently, replacing any harsh overhead light; soft golden bounce from the washbasin below, bathroom background in warm dim shadow. Intimate golden grade: honey skin tones, warm muted background, no clinical highlights, no blue. Mood of finally recognizing oneself. Face centered in frame within the central vertical third, eyes on the upper-third line. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, smile, makeup glamour look, harsh top light, cold light, distorted reflection, warped mirror, extra person, deformed face, asymmetric eyes, camera shake, morphing`

**CONTINUIDAD:** Se genera como PAREJA del C6: mismo espejo, misma posición, misma óptica 85mm; cambian solo expresión, mandíbula y luz (dura fría cenital → lateral cálida). Cierra el círculo del motivo. Overlay en post: «Existe un ángulo para cada herida.» El parpadeo lento es el punto de salida del fundido hacia el plano 14.

---

## PLANO 14 · 47.4–52.4 · «El eje» — TÍTULO

| Campo | Valor |
|---|---|
| Tipo | Card de título — fondo abstracto (cubierta y lockup **INNER AXIS · Lara Lawn** en POST) |
| Cámara | Push-in lentísimo, casi subliminal |
| Óptica | 85mm, f/2.0, bloom óptico natural |
| Luz | Única fuente: filo vertical de luz dorada en el centro exacto, que se intensifica y florece |
| Paleta | Negro cálido (carbón con subtono marrón), oro puro en el eje, partículas ámbar; cero azul |
| Dual | El eje de luz es una VERTICAL centrada: a prueba de ambos formatos por construcción |
| Acción (1 beat abstracto) | El filo vertical emerge de la penumbra, se intensifica con bloom suave y respira una vez; partículas doradas derivan; la superficie inferior tipo espejo negro lo refleja |

**SEEDANCE PROMPT (C14):**
```
Abstract cinematic title background, extremely slow almost subliminal push-in. A dark warm charcoal-black void with a subtly reflective black-mirror surface at the bottom of frame. A single thin vertical axis of golden light emerges at the exact center of the frame, slowly intensifying with a soft optical bloom, breathing once with a gentle pulse of brightness; tiny golden dust particles drift slowly around the beam; the black mirror surface below carries its warm reflection. No objects, no people, no symbols. Warm black palette with charcoal-brown undertones, pure gold in the light axis, amber particles, zero blue, zero cold white. Mood of stillness, depth and revelation, like a held breath. The light axis locked on the exact vertical center within the central third, generous dark margins. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, letters, typography, book, objects, people, faces, hands, lens flare streaks, blue light, cold tones, busy particles, strobe, camera shake`

**CONTINUIDAD:** TODO el contenido tipográfico en POST: la cubierta de INNER AXIS emerge del reflejo del espejo negro (transición desde el fundido del C13), «Lara Lawn» en cuerpo menor debajo, columna central estricta. El filo de luz ES el «eje» de Inner Axis y reaparece en el plano 15: mismo asset/grade. VO lentísima, dicha como un secreto.

---

## PLANO 15 · 52.4–60.0 · «Los tres formatos» — CTA

| Campo | Valor |
|---|---|
| Tipo | Card CTA — bodegón de producto simétrico (lockup y CTA en POST) |
| Cámara | Bloqueada con push-in extremadamente lento, **intensidad de luz ESTABLE todo el clip** (el fundido a negro se hace en post para clavar el timing del beat final) |
| Óptica | 50mm, f/4 — bodegón en foco |
| Luz | Dorada cenital estable (softbox cálido) + filo vertical dorado tras el libro, alineado con el lomo — el eje del plano 14 persiste |
| Paleta | Fondo casi negro cálido, nogal oscuro, oro estable; pantalla del móvil cálida, nunca azul |
| Dual | Bodegón compuesto DENTRO del tercio central: libro en el eje, móvil y auriculares pegados en triángulo compacto |
| Acción (1 beat) | Quietud de producto: solo el drift lentísimo de cámara y la respiración sutil del filo de luz. Los tres formatos se VEN antes de pedirse |

**SEEDANCE PROMPT (C15):**
```
Symmetrical product still-life shot, locked-off camera with an extremely slow push-in, stable constant lighting throughout the entire clip. On a dark walnut wood surface against a warm near-black backdrop: a hardcover book standing upright at the exact center of frame with a plain deep-charcoal linen cover, completely blank with no printing; to its left, close to the book, a smartphone propped at a slight angle with a softly glowing warm blank screen; to its right, close to the book, a pair of matte black over-ear headphones resting elegantly. All three objects grouped in a compact triangle within the central third of frame. Steady elegant golden overhead softbox light on the still-life; behind the book, a thin vertical blade of golden light on the backdrop, aligned with the book's spine, breathing subtly. Warm near-black background, dark walnut browns, stable gold highlights, warm screen glow, zero blue. Mood of calm, premium restraint, quiet confidence. Cinematic, shallow depth of field, 35mm film grain, photorealistic.
```
**NEGATIVE:** `text, captions, watermark, logo, subtitles, letters on book cover, screen text, screen interface, icons, price tags, hands, people, reflections of crew, blue screen glow, cluttered props, harsh speculars, camera shake, morphing, fade to black, black frames`

**CONTINUIDAD:** En POST: arte de cubierta compuesto sobre el libro y la pantalla del móvil; lockup «INNER AXIS · Lara Lawn» arriba; overlay CTA «Ya disponible: libro electrónico, audiolibro y físico» bajo el bodegón; **fundido a negro en post** dejando 0.5s solo el filo de luz, silencio absoluto, negro total a 60.0s exactos. El filo debe casar en color con el del C14. *(Versión EN: si la edición física real es tapa blanda, sustituir `hardcover` por `paperback` en el prompt — el copy EN dice «print», que cubre ambas.)*

---

## Anexo · Checklist de postproducción

1. **Overlays tipográficos** (ES y EN según máster): tipografía editorial serif de alto contraste o sans humanista; blanco cálido sobre imagen, tracking amplio; entrada por opacidad (nunca animaciones juguetonas). Siempre en columna central, safe-area común 9:16/16:9.
2. **Dígitos 3·5·8** compuestos sobre el plate C4d (estilo pintado a mano envejecido, tres variantes).
3. **Micro-rótulo** plano 8: «Caso real — V. S. Ramachandran, años 90» / «Real case — V. S. Ramachandran, 1990s».
4. **La alarma**: nace a 3.5s, crece por bloques, máximo a 21.6s, se apaga en el fotograma de apertura del meñique (~34.2s). Es el truco de conversión somático de la pieza: mimarlo en la mezcla.
5. **Lip-sync** plano 2 (voz femenina frágil) y voz masculina en off plano 3.
6. **Fundidos**: plano 13→14 (negro cálido desde el parpadeo), plano 15 fundido final en post (0.5s de filo de luz, negro a 60.0s).
7. **Loudness**: mezclar para móvil primero (el 85% del consumo será con altavoz de teléfono o auriculares); comprobar que la pieza funciona COMPLETA en mute solo con overlays.
8. **Entrega**: máster 16:9 4K + máster 9:16 nativo recortado del mismo timeline; subtítulos quemados opcionales para versiones de paid media.

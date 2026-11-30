# 03 · Reels de captación y de marca personal (cabeza parlante)

| | Captación | Marca personal |
|---|---|---|
| Para qué | Que un **propietario** te escriba para vender o tasar | Que te **conozcan y confíen** en vos |
| Temas | cuánto vale mi casa, errores al vender, cuánto tarda, documentos | tu historia, un día de trabajo, opiniones, detrás de escena |
| Duración | 30–50 s | 30–60 s |
| Gráficos | listas de pasos, números, ✓/✗, logo fijo | pocos: palabras gigantes, texto detrás de la cabeza |
| CTA | «escribime TASACIÓN por privado» | seguime / pregunta para comentar |

El detalle de cada estilo está en `Reels con Claude/Estilos/Captacion/estilo.md` y `Estilos/Marca personal/estilo.md`.
⚠️ Los dos son **borradores**: el primer reel de cada tipo sirve para ajustarlos y aprobarlos.

## 1 · Guion (opcional, recomendado)
> *Dame 5 ideas de reels de captación para propietarios de Roldán y escribí el guion del primero.*

Estructura: **gancho** (0–3 s) → **3 puntos máximo** → **prueba** (dato o caso) → **CTA**.

## 2 · Grabar
- Celular vertical a la altura de los ojos, luz de frente (ventana), micrófono corbatero si hay.
- Una toma por reel. Si te equivocás, **repetí la frase entera**: Claude corta la toma falsa.
- 1 segundo de silencio al principio y al final.

## 3 · Hacer el reel
Copiá la toma a `Bandeja/` y decí:
> *Hacé un reel de captación con la toma que dejé en la Bandeja.*
> *Reel de marca personal con la toma de hoy, con texto detrás de la cabeza.*

Claude crea `Captacion/AAAA-MM-DD · <tema>/` (o en `Marca personal/`), te hace una entrevista corta (calidad, revisión guiada o rápida, música) y edita en pasadas:
1. Transcribe y **te muestra la transcripción**: decís qué palabras están mal y qué sacar.
2. Corta silencios y tomas falsas → vista previa.
   - **Si grabaste de corrido repitiendo cada frase varias veces**, pedí: *«Buscá la mejor toma de cada parte del guion y separame las candidatas»*. Claude arma `tomas-candidatas/` (un clip con audio por intento, ★ la elegida, ☆ la segunda) y un primer corte; después le decís *«en el Gancho usá la D»*.
3. (Marca personal) recorta tu figura para poner texto detrás.
4. Subtítulos: **te muestra las palabras clave** → aprobás.
5. **Plan de gráficos** (qué aparece y cuándo) → aprobás → render.
6. Sonido y máster → `FINAL - ….mp4` + `portada.png`. Si la voz suena apagada o con ruido (micrófono de mano, celular), Claude la limpia con IA (DeepFilterNet; la primera vez pide permiso para instalarlo). Si suena rara, pedile versiones para comparar.

## 4 · Ajustar el estilo
Al terminar decí qué cambiarías (*«la palabra clave más chica»*, *«sin logo fijo»*) y pedí:
> *Guardá estas notas en el estilo de captación y marcalo como aprobado.*

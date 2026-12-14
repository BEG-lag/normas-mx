<p align="center">
  <a href="https://pivotek.mx"><img src="assets/pivotek-logo.svg" alt="PIVOTEK" width="200"></a>
</p>

<h1 align="center">normas-mx</h1>
<p align="center"><b>Las Normas Oficiales Mexicanas, con su historial en el Diario Oficial de la Federación</b></p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

<p align="center">
  <a href="https://github.com/BEG-lag/normas-mx/actions/workflows/update.yml"><img alt="Actualización del catálogo" src="https://github.com/BEG-lag/normas-mx/actions/workflows/update.yml/badge.svg"></a>
  <a href="https://github.com/BEG-lag/normas-mx/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/BEG-lag/normas-mx/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Normas" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FBEG-lag%2Fnormas-mx%2Fmain%2Fdata%2Fmeta.json&query=%24.totales.normas&label=normas&color=cfff45&labelColor=0a0c10">
  <img alt="DOF leído hasta" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FBEG-lag%2Fnormas-mx%2Fmain%2Fdata%2Fmeta.json&query=%24.fuente.cobertura_hasta&label=DOF%20le%C3%ADdo%20hasta&color=7fd8ff&labelColor=0a0c10">
  <img alt="Licencia: MIT" src="https://img.shields.io/badge/licencia-MIT-eceee6?labelColor=0a0c10">
</p>

<!-- demo:start -->
<p align="center">
  <img src="assets/demo.gif" alt="Grabación del sitio en vivo: el catálogo filtrado al sector energía (183 normas); al buscar NOM-016-ENER con el filtro Vigente el en el 1 de junio de 2020 se ve que entonces regía NOM-016-ENER-2016, del 14 de enero de 2017 al 15 de febrero de 2026, cuando entró la edición 2025; el filtro Consulta pública abierta muestra 10 proyectos, cada uno con su último día para comentar (6 de febrero de 2027 en los más recientes); y la sección Alertas ofrece un feed Atom por sector." width="100%">
</p>
<p align="center"><sub>Grabación real del <a href="https://beg-lag.github.io/normas-mx/">sitio en vivo</a> hecha con <a href="scripts/demo.mjs"><code>scripts/demo.mjs</code></a>. <a href="assets/demo.mp4">Versión MP4</a>.</sub></p>
<!-- demo:end -->

**normas-mx** es un catálogo abierto de las Normas Oficiales Mexicanas (NOM) armado con lo que
publica el *Diario Oficial de la Federación* (DOF) y con el *Catálogo Mexicano de Normas* de la
Secretaría de Economía. Por cada norma junta su ciclo de vida:
proyecto, respuesta a comentarios, publicación definitiva, entrada en vigor, modificaciones,
aclaraciones, prórrogas y cancelación, cada paso con su fecha y su liga a la nota oficial. Encima de
eso calcula un **estatus** (vigente, por entrar en vigor, en proyecto o cancelada) con reglas
publicadas en este README. GitHub Actions lo rehace cada día.

**Sitio:** [beg-lag.github.io/normas-mx](https://beg-lag.github.io/normas-mx/) · **Datos:**
[`data/`](data) · **Esquema:** [`schema/normas.schema.json`](schema/normas.schema.json) ·
**Fuentes:** [`docs/fuentes.md`](docs/fuentes.md)

> **Advertencia.** Proyecto independiente y no oficial. No constituye opinión legal ni asesoría de
> cumplimiento. La única versión con validez oficial de una norma es la publicada en el
> [Diario Oficial de la Federación](https://dof.gob.mx). El estatus es un cálculo automático sobre
> los títulos y transitorios publicados; antes de actuar, valídalo en el DOF y con la autoridad
> normalizadora competente.

## Qué contiene

Carga del 14 de diciembre de 2026: el sumario del DOF del 1 de enero de 2025 al 14 de diciembre de
2026 y las 826 fichas de NOM del Catálogo Mexicano de Normas consultadas ese día.

| | |
| --- | --- |
| Normas (series) | **942**, de 36 dependencias |
| Estatus | 764 vigentes, 10 por entrar en vigor, 28 en proyecto, 140 canceladas |
| Con actividad en el DOF desde 2025 | 110 |
| Con ficha en el Catálogo de la SE | 789 |
| Eventos en el historial | **3,054**: 159 notas del sumario del DOF, 2,081 publicaciones del DOF tomadas del historial de las fichas del Catálogo y 814 entradas en vigor |
| Historial más antiguo | 14-10-1993 |
| Con un proyecto de cambio en trámite | 60 |
| Energía (SENER, ASEA, CNSNS, CRE y materia energética de otras dependencias) | **183** (128 vigentes, 5 por entrar en vigor, 16 en proyecto, 34 canceladas) |
| Consultas públicas abiertas | 10 (con su último día para comentar) |

Los distintivos de arriba leen `data/meta.json`, así que se actualizan solos.

## Cobertura: de dónde sale cada tramo

- **Desde el 1 de enero de 2025:** cada nota del sumario del DOF que menciona una NOM, leída del
  archivo de [dof-diario](https://github.com/BEG-lag/dof-diario) hasta su última edición
  (`fuente.cobertura_hasta`). Historial completo para todo lo publicado en ese rango.
- **Antes de 2025:** las publicaciones que la ficha de cada norma en el **Catálogo Mexicano de
  Normas** registra en su historial, cada una con su liga al DOF, más la fecha de publicación, la
  de entrada en vigor, el estado y las claves que la norma canceló. Cada evento dice de qué fuente
  vino (`fuente`: `dof_diario` o `catalogo_se`).
- **[BRECHA DE DATO]:** lo que ninguna de las dos trae. Hoy, 462 normas no tienen a la vista el
  proyecto que dio origen a su publicación definitiva (el Catálogo no siempre lo registra) o solo se
  conocen porque otra norma dice que las canceló. Cada una lo dice en `brecha_de_dato` y
  `brecha_motivo`.
- Quedan fuera las Normas Mexicanas (NMX), que no son obligatorias, y 4 fichas del Catálogo sin
  ningún dato fechado.

## Reglas del estatus

Se aplican en este orden, con la fecha de corte `estatus_al` (hora de la Ciudad de México):

| Estatus | Regla | Confianza |
| --- | --- | --- |
| **Cancelada** | Hay un aviso de cancelación posterior a la última publicación definitiva; o una norma nueva dice en su título que la cancela ("cancela a la NOM-...") y ya entró en vigor (sustitución); o es una norma de emergencia que cumplió seis meses de vigencia, más seis si se prorrogó; o es un proyecto que otro proyecto dejó sin efecto. | alta (aviso); media (sustitución, vencimiento o proyecto cancelado) |
| **Por entrar en vigor** | La publicación definitiva más reciente está en el archivo y su fecha de entrada en vigor es posterior a hoy. | alta (media si la fecha es estimada) |
| **Vigente** | La publicación definitiva más reciente ya entró en vigor y no hay cancelación posterior. Si la norma es anterior a 2025, basta con que el DOF registre después un acto que la supone en vigor (modificación, aclaración, criterio de interpretación, prórroga, aviso de vigencia, programa o convocatoria que la aplica, proyecto de modificación o de cancelación) y ninguna cancelación: se marca **[SUPUESTO]**. | alta; media si es anterior a 2025 o falta la fecha de vigor |
| **En proyecto** | Solo hay proyecto, aviso de consulta pública o respuesta a comentarios, sin publicación definitiva. | alta |
| **Sin determinar** | El archivo la menciona pero no alcanza para decidir. **[BRECHA DE DATO]** | baja |

**Catálogo de la SE.** Después se compara con el estado que la Secretaría de Economía da a la misma
edición en su ficha. Si el cálculo es de confianza media o baja (una norma anterior a 2025 sin
publicación definitiva a la vista, o sin fecha de entrada en vigor), manda el Catálogo
(`estatus_regla: catalogo_se`, confianza alta). Si el cálculo es de confianza alta y no coincide, se
conserva y se marca `discrepancia` (hoy, ninguna). Si una edición se canceló y después se publicó
el proyecto de una nueva, la serie queda *en proyecto*.

Además, `proyecto_en_curso` es `true` si hay un proyecto publicado después de la última publicación
definitiva: una nueva edición, una modificación o una cancelación en trámite. En el sitio, el filtro
*En proyecto* incluye esas normas vigentes.

**Entrada en vigor.** El sumario solo trae títulos; la fecha sale del primer transitorio de cada
publicación definitiva, de emergencia o modificación, que se lee una vez del texto en SIDOF y se
guarda en [`data/vigor.json`](data/vigor.json) con la frase citada tal cual. Reglas:

- *N días naturales* siguientes o contados a partir de la publicación: fecha de publicación + N.
  Comprobado contra la ficha oficial de NOM-035-ENER-2025 en el Catálogo Mexicano de Normas
  (publicada el 20-08-2025, en vigor el 16-02-2026).
- *N días hábiles*: se saltan sábados y domingos, no los días inhábiles oficiales. **[ESTIMADO]**
- *N días* sin decir si son naturales: se leen naturales. **[ESTIMADO]**
- *N meses*: misma fecha del mes que corresponda. *Al día siguiente*: publicación + 1. Fecha
  expresa: esa fecha.
- Entrada en vigor escalonada: se toma la primera etapa y la regla lo dice.
- Si no hay texto o frase, la fecha queda en `null` con **[BRECHA DE DATO]** (hoy: NOM-005-STPS-2025,
  que SIDOF publica como archivo descargable).

**Series.** Una serie es número más autoridad, sin año: une `PROY-NOM-035-ENER-2024` con
`NOM-035-ENER-2025`. Las siglas viejas se unen con las actuales (SCFI con SE, SCT con SICT, SAGARPA
con SAG) porque las dependencias cambiaron de nombre sin cambiar la numeración; la clave original se
conserva en cada evento. Las normas de emergencia (`NOM-EM-`) son series aparte.

## Vigencia por fecha, consultas y alertas

- **Qué regía en una fecha.** Cada norma trae `vigencias`: el periodo en que rigió cada edición
  publicada, desde su entrada en vigor hasta el primer día en que ya no rige (efecto de su
  cancelación, entrada en vigor de la edición que la sustituye o vencimiento si es de emergencia).
  Una edición rige en la fecha F si `desde <= F < hasta`; `hasta: null` es que sigue en vigor. En el
  sitio, el filtro **Vigente el** muestra qué edición regía ese día. Ejemplo: el 1 de enero de 2020
  regía NOM-008-TUR-2002; desde el 8 de julio de 2026 rige NOM-008-TUR-2022.
- **Plazo de consulta pública.** De cada aviso de consulta publicado desde 2025 se lee el plazo
  ("dentro de los 60 días naturales contados a partir de...") y se calcula el último día para
  comentar (`comentarios_hasta` en el evento, `consulta` en la norma, caché en
  [`data/consulta.json`](data/consulta.json)). Si el plazo se cuenta *a partir de la fecha de
  publicación*, ese día es el primero; si dice *siguientes* o *a partir del día siguiente*, el
  primero es el día siguiente. Los días inhábiles no se descuentan: **verifica el plazo en el aviso
  antes de presentar comentarios.** En el sitio, el filtro **Consulta pública abierta**.
- **Alertas.** Un feed Atom por sector en [`docs/feeds/`](docs/feeds) (`todas.xml`,
  `energia.xml`, `salud.xml`...) con los proyectos y su plazo, publicaciones, entradas en vigor y
  cancelaciones del último año. Se abren en cualquier lector de feeds o se convierten en correo con
  un servicio de feed a correo. Ejemplo:
  `https://beg-lag.github.io/normas-mx/feeds/energia.xml`.

## Fuentes

El detalle, con semáforo, está en [`docs/fuentes.md`](docs/fuentes.md). En resumen:

- **VERDE · DOF vía dof-diario:** el sumario diario desde 2025 y el texto de cada nota en SIDOF.
- **VERDE (con reserva) · Catálogo Mexicano de Normas** (Secretaría de Economía, hoy en
  [PLATIICA](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/)): se lee
  cada semana por su API pública. Se toman solo hechos de cada NOM, con la liga a su ficha y la
  fecha de consulta, como piden los términos de gob.mx. El fundamento, la reserva sobre el artículo
  108 de la LFDA y el procedimiento de retiro están en [`DATA-LICENSE.md`](DATA-LICENSE.md); el
  borrador del escrito a la Dirección General de Normas, en
  [`docs/solicitud-dgn.md`](docs/solicitud-dgn.md).
- **ROJO · SINEC:** el dominio anterior del Catálogo ya no resuelve.

## Usa los datos

| Archivo | Qué es |
| --- | --- |
| [`data/normas.json`](data/normas.json) | El catálogo completo: una entrada por serie con estatus, ediciones e historial |
| [`data/normas.csv`](data/normas.csv) | Una fila por norma, para hojas de cálculo |
| [`data/eventos.csv`](data/eventos.csv) | Una fila por evento del historial |
| [`data/vigor.json`](data/vigor.json) | La frase de entrada en vigor leída de cada publicación |
| [`data/catalogo_se.json`](data/catalogo_se.json) | Los hechos de cada ficha de NOM del Catálogo, con su liga y fecha de consulta |
| [`data/consulta.json`](data/consulta.json) | El plazo de consulta pública leído de cada aviso |
| [`docs/feeds/`](docs/feeds) | Feeds Atom de alertas, uno por sector |
| [`data/meta.json`](data/meta.json) | Totales y cobertura |

```bash
curl -s https://raw.githubusercontent.com/BEG-lag/normas-mx/main/data/normas.json \
  | jq '.normas[] | select(.energia and .estatus == "por_entrar_en_vigor") | {clave, entrada_en_vigor}'
```

```json
{ "clave": "NOM-042-NUCL-2026", "entrada_en_vigor": "2027-01-11" }
{ "clave": "NOM-022-ENER/SE-2025", "entrada_en_vigor": "2027-01-19" }
```

Cada evento trae `fecha`, `tipo`, `clave`, el título tal cual lo publicó el DOF, la dependencia, la
liga oficial (`url`), el número de nota de SIDOF y su `fuente`. Cada norma trae además
`catalogo_se` (estado, fechas, comité y producto según su ficha, con `ficha` y `consultado`),
`catalogo_se_url`, `discrepancia`, `vigencias` y `consulta`. Los eventos de tipo `entrada_en_vigor` son
calculados (`"derivado": true`) y su `detalle` cita la frase del transitorio.

**Tipos de evento:** `proyecto`, `proyecto_modificacion`, `proyecto_cancelacion`,
`respuesta_comentarios`, `definitiva`, `emergencia`, `entrada_en_vigor`, `modificacion`,
`aclaracion`, `interpretacion`, `prorroga`, `aviso_vigencia`, `cancelacion`,
`cancelacion_propuesta` y `referencia` (otra publicación que la aplica o la cita).

## El sitio

HTML, CSS y JavaScript simples en [`docs/`](docs), sin compilación ni scripts de terceros. Busca por
clave o palabras (sin acentos ni mayúsculas), filtra por **dependencia**, **sector** y **estatus**,
y por **actividad** (solo las que aparecen en el DOF desde 2025), y abre el historial de cada norma
con sus ligas al DOF y a su ficha del Catálogo. La vista de **energía** resume las normas
del sector, las próximas entradas en vigor y los proyectos en trámite, y liga a
[radar-energia](https://beg-lag.github.io/radar-energia/) (`?q=NOM-...`) las normas con
publicaciones dentro de su archivo, que empieza el 20-08-2026. En español e inglés, con
ligas para compartir (`#NOM-035-ENER`), revisado en celular a 320 y 375 px.

## Cómo funciona

```mermaid
flowchart LR
    A["cron 09:30 y 23:30<br/>Ciudad de México"] --> B["checkout de<br/>BEG-lag/dof-diario"]
    B --> C["notas que mencionan<br/>una NOM"]
    C --> D["clasificar el acto<br/>y unir por serie"]
    C -- "solo publicaciones nuevas" --> E[("SIDOF<br/>/notas/nota/{id}")]
    E --> F["data/vigor.json<br/>frase de entrada en vigor"]
    D --> G["estatus con<br/>reglas publicadas"]
    F --> G
    G --> H["data/ y docs/data/<br/>pytest + JSON Schema"]
    H --> I["commit y<br/>GitHub Pages"]
```

| Horario (cron, UTC) | Ciudad de México (UTC-6) | Para qué |
| --- | --- | --- |
| `30 15 * * *` | 09:30 | después de que dof-diario guarda la edición matutina (08:15) |
| `30 5 * * *` | 23:30 | después de que guarda las vespertinas (22:15) |
| `0 16 * * 1` | lunes 10:00 | vuelve a leer el Catálogo Mexicano de Normas (`normas-mx catalogo`) |

Aunque no haya notas nuevas, el estatus se recalcula cada día: una norma pasa sola de *por entrar en
vigor* a *vigente* cuando llega su fecha.

## Córrelo tú

```bash
git clone https://github.com/BEG-lag/dof-diario ../dof-diario
uv sync
uv run normas-mx catalogo                                # lee el Catálogo de la SE (opcional)
uv run normas-mx build --fetch --dof-dir ../dof-diario   # lee en SIDOF solo lo nuevo
uv run pytest                                            # pruebas + validación del dataset
python -m http.server 8000 --directory docs              # abre http://localhost:8000
```

## Estructura

```text
src/normas_mx/
  clave.py       reconoce y normaliza claves de NOM (PROY-NOM035ENER2024, NOM- 059-SSA1-2015...)
  clasifica.py   tipo de acto de cada nota y normas que cancela
  vigor.py       frase de entrada en vigor y cálculo de la fecha
  catalogo.py    une por serie, ordena el historial y calcula el estatus
  catalogo_se.py lee las fichas de NOM del Catálogo Mexicano de Normas
  consulta.py    plazo de consulta pública de cada aviso
  feeds.py       feeds Atom de alertas por sector
  etiquetas.py   dependencias, sectores y materia energética
  sidof.py       cliente SIDOF: secuencial, reintentos, User-Agent
  cli.py         normas-mx build
scripts/         demo.mjs: graba la demostración del README con el sitio publicado
schema/          JSON Schema del catálogo
data/            el catálogo en JSON y CSV, la caché de entrada en vigor y meta.json
docs/            el sitio de GitHub Pages y fuentes.md
tests/           pruebas con notas reales del DOF y validación del dataset
```

## Límites conocidos

- Lo que sale del DOF desde 2025 se basa en los **títulos** del sumario más el primer transitorio:
  si una norma se cancela en el cuerpo de otra sin decirlo en el título, el cálculo no lo ve (el
  Catálogo suele corregirlo después).
- Antes de 2025, el historial es el que registra cada ficha del Catálogo; no siempre incluye el
  proyecto ni las aclaraciones. **[BRECHA DE DATO]**
- El cálculo de días hábiles no descuenta días inhábiles oficiales. **[ESTIMADO]**
- La vigencia de las normas de emergencia se calcula en seis meses más una prórroga; si un
  instrumento fija otro plazo, hay que leerlo. **[ESTIMADO]**
- Algunas fichas del Catálogo marcan *Pendiente* normas de 1999 a 2001 sin fecha de entrada en
  vigor; se respeta ese estado.

## Licencia

Código bajo [MIT](LICENSE). Lo que agrega el proyecto, en dominio público
([CC0 1.0](DATA-LICENSE.md)); los textos del DOF no son objeto de derecho de autor; los hechos del
Catálogo de la SE se publican con atribución, liga y fecha de consulta. Detalle en
[`DATA-LICENSE.md`](DATA-LICENSE.md). Hecho por Benjamín Esponda García ·
[pivotek.mx](https://pivotek.mx).

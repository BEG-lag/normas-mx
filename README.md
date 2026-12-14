<p align="center">
  <a href="https://pivotek.mx"><img src="assets/pivotek-logo.svg" alt="PIVOTEK" width="200"></a>
</p>

<h1 align="center">normas-mx</h1>
<p align="center"><b>Mexico's Normas Oficiales Mexicanas, with their history in the Diario Oficial de la Federación</b></p>

<p align="center">
  <b>English</b> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <a href="https://github.com/BEG-lag/normas-mx/actions/workflows/update.yml"><img alt="Catalog update" src="https://github.com/BEG-lag/normas-mx/actions/workflows/update.yml/badge.svg"></a>
  <a href="https://github.com/BEG-lag/normas-mx/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/BEG-lag/normas-mx/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Standards" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FBEG-lag%2Fnormas-mx%2Fmain%2Fdata%2Fmeta.json&query=%24.totales.normas&label=standards&color=cfff45&labelColor=0a0c10">
  <img alt="DOF read through" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FBEG-lag%2Fnormas-mx%2Fmain%2Fdata%2Fmeta.json&query=%24.fuente.cobertura_hasta&label=DOF%20read%20through&color=7fd8ff&labelColor=0a0c10">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-eceee6?labelColor=0a0c10">
</p>

<!-- demo:start -->
<p align="center">
  <img src="assets/demo.gif" alt="Recording of the live site: the catalog filtered to the energy sector (183 standards); searching NOM-016-ENER with the In force on filter set to 1 June 2020 shows that NOM-016-ENER-2016 applied then, from 14 January 2017 until 15 February 2026, when the 2025 edition took over; the Open public consultation filter lists 10 drafts, each with its comment deadline (6 February 2027 for the newest); and the Alerts section offers one Atom feed per sector." width="100%">
</p>
<p align="center"><sub>Real recording of <a href="https://beg-lag.github.io/normas-mx/">the live site</a> made with <a href="scripts/demo.mjs"><code>scripts/demo.mjs</code></a>. <a href="assets/demo.mp4">MP4 version</a>.</sub></p>
<!-- demo:end -->

**normas-mx** is an open catalog of Mexico's mandatory technical standards, the *Normas Oficiales
Mexicanas* (NOM), built from what the *Diario Oficial de la Federación* (DOF, the official federal
gazette) publishes and from the Secretaría de Economía's *Catálogo Mexicano de Normas*. For each
standard it gathers the life cycle: draft, response to public
comments, final publication, entry into force, amendments, corrections, extensions and
cancellation, each step with its date and a link to the official note. On top of that it computes a
**status** (in force, not yet in force, draft or cancelled) with rules documented below. GitHub
Actions rebuilds it every day.

**Site:** [beg-lag.github.io/normas-mx](https://beg-lag.github.io/normas-mx/) · **Data:**
[`data/`](data) · **Schema:** [`schema/normas.schema.json`](schema/normas.schema.json) ·
**Sources:** [`docs/fuentes.md`](docs/fuentes.md) (in Spanish)

> **Disclaimer.** Independent, unofficial project. It is not legal advice and does not constitute a
> legal opinion. The only authoritative version of a standard is the one published in the
> [Diario Oficial de la Federación](https://dof.gob.mx). The status is an automatic computation over
> published titles and transitory articles; check it against the DOF and the competent
> standardizing authority before relying on it.

## What it contains

Load of 14 December 2026: the DOF table of contents from 1 January 2025 through 14 December 2026
and the 826 NOM records of the Catálogo Mexicano de Normas consulted that day.

| | |
| --- | --- |
| Standards (series) | **942**, from 36 agencies |
| Status | 764 in force, 10 not yet in force, 28 drafts, 140 cancelled |
| With DOF activity since 2025 | 110 |
| With a record in the SE catalog | 789 |
| History events | **3,054**: 159 DOF table-of-contents notes, 2,081 DOF publications taken from the catalog records' history and 814 entries into force |
| Oldest history | 1993-10-14 |
| With a pending draft change | 60 |
| Energy (SENER, ASEA, CNSNS, CRE and energy topics from other agencies) | **183** (128 in force, 5 not yet in force, 16 drafts, 34 cancelled) |
| Open public consultations | 10 (with their last day for comments) |

The badges above read `data/meta.json`, so they update themselves.

## Coverage: where each stretch comes from

- **Since 1 January 2025:** every DOF table-of-contents note that mentions a NOM, read from the
  [dof-diario](https://github.com/BEG-lag/dof-diario) archive through its last edition
  (`fuente.cobertura_hasta`). Complete history for everything published in that range.
- **Before 2025:** the publications that each standard's record in the **Catálogo Mexicano de
  Normas** lists in its history, each with its DOF link, plus publication date, entry-into-force
  date, status and the codes the standard cancelled. Each event says where it came from (`fuente`:
  `dof_diario` or `catalogo_se`).
- **[BRECHA DE DATO] (data gap):** what neither source has. Today 462 standards lack the draft that
  led to their final publication (the catalog does not always list it) or are only known because
  another standard says it cancelled them. Each says so in `brecha_de_dato` and `brecha_motivo`.
- Voluntary standards (NMX) are left out, as are 4 catalog records with no dated data at all.

## Status rules

Applied in this order, as of the cut-off date `estatus_al` (Mexico City time):

| Status | Rule | Confidence |
| --- | --- | --- |
| **cancelada** (cancelled) | A cancellation notice after the latest final publication; or a new standard says in its title that it cancels this one ("cancela a la NOM-...") and is already in force (replacement); or an emergency standard reached six months, plus six if extended; or a draft that another draft voided. | high (notice); medium (replacement, expiry or voided draft) |
| **por_entrar_en_vigor** (not yet in force) | The latest final publication is in the archive and its entry-into-force date is after today. | high (medium if the date is estimated) |
| **vigente** (in force) | The latest final publication is already in force and nothing cancelled it. For standards older than 2025 it is enough that the DOF later records an act that presumes it is in force (amendment, correction, interpretation, extension, notice that it remains in force, a program or call that applies it, a draft amendment or cancellation) and no cancellation; it is flagged **[SUPUESTO]** (assumption). | high; medium if older than 2025 or the date is missing |
| **en_proyecto** (draft) | Only a draft, public consultation notice or response to comments, with no final publication. | high |
| **sin_determinar** (undetermined) | Mentioned, but not enough to decide. **[BRECHA DE DATO]** | low |

**SE catalog.** The result is then compared with the status the Secretaría de Economía gives the
same edition in its record. If the computation has medium or low confidence (a pre-2025 standard
with no final publication in view, or no entry-into-force date), the catalog prevails
(`estatus_regla: catalogo_se`, high confidence). If the computation has high confidence and
disagrees, it is kept and flagged `discrepancia` (none today). If an edition was cancelled and a
draft of a new one was published afterwards, the series is *en_proyecto*.

`proyecto_en_curso` is `true` when a draft was published after the latest final publication: a new
edition, an amendment or a cancellation in progress. On the site, the *Draft* filter includes those
standards in force.

**Entry into force.** The table of contents only has titles; the date comes from the first
transitory article of each final, emergency or amending publication, read once from the SIDOF text
and stored in [`data/vigor.json`](data/vigor.json) with the phrase quoted verbatim. Rules:

- *N calendar days* following or counted from publication: publication date + N. Checked against
  the official record of NOM-035-ENER-2025 in the Catálogo Mexicano de Normas (published
  2025-08-20, in force 2026-02-16).
- *N business days*: weekends are skipped, official holidays are not. **[ESTIMADO]** (estimate)
- *N days* with no qualifier: read as calendar days. **[ESTIMADO]**
- *N months*: same day of the resulting month. *The day after*: publication + 1. An explicit date:
  that date.
- Staged entry into force: the first stage is used and the rule says so.
- No text or no phrase: the date is `null` with **[BRECHA DE DATO]** (today: NOM-005-STPS-2025,
  which SIDOF publishes as a download).

**Series.** A series is number plus authority, without the year: it links
`PROY-NOM-035-ENER-2024` with `NOM-035-ENER-2025`. Old agency codes are merged with current ones
(SCFI with SE, SCT with SICT, SAGARPA with SAG) because agencies were renamed without renumbering
their standards; each event keeps the original code. Emergency standards (`NOM-EM-`) are separate
series.

## In force on a date, consultations and alerts

- **What applied on a date.** Each standard has `vigencias`: the period each published edition
  applied, from its entry into force to the first day it no longer applies (its cancellation, the
  entry into force of the edition replacing it, or expiry for emergency standards). An edition
  applies on date D if `desde <= D < hasta`; `hasta: null` means still in force. On the site, the
  **In force on** filter shows which edition applied that day. Example: on 1 January 2020
  NOM-008-TUR-2002 applied; since 8 July 2026 NOM-008-TUR-2022 does.
- **Public consultation deadline.** From each consultation notice published since 2025 the period
  is read ("within 60 calendar days counted from...") and the last day for comments is computed
  (`comentarios_hasta` on the event, `consulta` on the standard, cache in
  [`data/consulta.json`](data/consulta.json)). If counted *from the publication date*, that day is
  the first; if it says *following* or *from the next day*, the next day is the first. Official
  holidays are not discounted: **check the deadline in the notice before filing comments.** On the
  site, the **Open public consultation** filter.
- **Alerts.** One Atom feed per sector in [`docs/feeds/`](docs/feeds) (`todas.xml`,
  `energia.xml`, `salud.xml`...) with drafts and their deadline, publications, entries into force
  and cancellations of the last year. Open them in any feed reader or turn them into email with a
  feed-to-email service. Example: `https://beg-lag.github.io/normas-mx/feeds/energia.xml`.

## Sources

Details, with a traffic light, in [`docs/fuentes.md`](docs/fuentes.md). In short:

- **GREEN · DOF via dof-diario:** the daily table of contents since 2025 and each note's text in
  SIDOF.
- **GREEN (with a caveat) · Catálogo Mexicano de Normas** (Secretaría de Economía, now on
  [PLATIICA](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/)): read
  weekly through its public API. Only facts about each NOM are taken, with the link to its record
  and the consultation date, as the gob.mx terms ask. The legal basis, the caveat about article 108
  of the Ley Federal del Derecho de Autor and the takedown procedure are in
  [`DATA-LICENSE.md`](DATA-LICENSE.md); the draft letter to the Dirección General de Normas is in
  [`docs/solicitud-dgn.md`](docs/solicitud-dgn.md).
- **RED · SINEC:** the catalog's former domain no longer resolves.

## Use the data

| File | What it is |
| --- | --- |
| [`data/normas.json`](data/normas.json) | The full catalog: one entry per series with status, editions and history |
| [`data/normas.csv`](data/normas.csv) | One row per standard, for spreadsheets |
| [`data/eventos.csv`](data/eventos.csv) | One row per history event |
| [`data/vigor.json`](data/vigor.json) | The entry-into-force phrase read from each publication |
| [`data/catalogo_se.json`](data/catalogo_se.json) | The facts of each NOM record in the SE catalog, with its link and consultation date |
| [`data/consulta.json`](data/consulta.json) | The public consultation period read from each notice |
| [`docs/feeds/`](docs/feeds) | Atom alert feeds, one per sector |
| [`data/meta.json`](data/meta.json) | Totals and coverage |

```bash
curl -s https://raw.githubusercontent.com/BEG-lag/normas-mx/main/data/normas.json \
  | jq '.normas[] | select(.energia and .estatus == "por_entrar_en_vigor") | {clave, entrada_en_vigor}'
```

```json
{ "clave": "NOM-042-NUCL-2026", "entrada_en_vigor": "2027-01-11" }
{ "clave": "NOM-022-ENER/SE-2025", "entrada_en_vigor": "2027-01-19" }
```

Field names and labels are in Spanish, as in the DOF. Each event has `fecha` (date), `tipo` (type),
`clave` (code), the title exactly as the DOF published it, the agency, the official link (`url`) and
the SIDOF note number and its `fuente` (source). Each standard also has `catalogo_se` (status,
dates, committee and product per its record, with `ficha` and `consultado`), `catalogo_se_url` and
`discrepancia`, `vigencias` and `consulta`. Events of type `entrada_en_vigor` are computed (`"derivado": true`) and their
`detalle` quotes the transitory phrase.

**Event types:** `proyecto`, `proyecto_modificacion`, `proyecto_cancelacion`,
`respuesta_comentarios`, `definitiva`, `emergencia`, `entrada_en_vigor`, `modificacion`,
`aclaracion`, `interpretacion`, `prorroga`, `aviso_vigencia`, `cancelacion`,
`cancelacion_propuesta` and `referencia` (another publication that applies or cites it).

## The site

Plain HTML, CSS and JavaScript in [`docs/`](docs), no build step and no third-party scripts. Search
by code or words (accents and case ignored), filter by **agency**, **sector** and **status**, and
**activity** (only those in the DOF since 2025), and open each standard's history with links to the
DOF and to its catalog record. The **energy** view summarizes the sector's
standards, upcoming entries into force and drafts in progress, and links to
[radar-energia](https://beg-lag.github.io/radar-energia/) (`?q=NOM-...`) the standards with
publications inside its archive, which starts on 2026-08-20. Spanish and English,
shareable links (`#NOM-035-ENER`), checked on phones at 320 and 375 px.

## How it works

```mermaid
flowchart LR
    A["cron 09:30 and 23:30<br/>Mexico City"] --> B["checkout of<br/>BEG-lag/dof-diario"]
    B --> C["notes that mention<br/>a NOM"]
    C --> D["classify the act<br/>and group by series"]
    C -- "new publications only" --> E[("SIDOF<br/>/notas/nota/{id}")]
    E --> F["data/vigor.json<br/>entry-into-force phrase"]
    D --> G["status with<br/>published rules"]
    F --> G
    G --> H["data/ and docs/data/<br/>pytest + JSON Schema"]
    H --> I["commit and<br/>GitHub Pages"]
```

| Schedule (cron, UTC) | Mexico City (UTC-6) | Why |
| --- | --- | --- |
| `30 15 * * *` | 09:30 | after dof-diario stores the morning edition (08:15) |
| `30 5 * * *` | 23:30 | after it stores the evening editions (22:15) |
| `0 16 * * 1` | Monday 10:00 | reads the Catálogo Mexicano de Normas again (`normas-mx catalogo`) |

Even with no new notes, status is recomputed daily: a standard moves from *not yet in force* to
*in force* on its own when its date arrives.

## Run it yourself

```bash
git clone https://github.com/BEG-lag/dof-diario ../dof-diario
uv sync
uv run normas-mx catalogo                                # reads the SE catalog (optional)
uv run normas-mx build --fetch --dof-dir ../dof-diario   # reads only new texts from SIDOF
uv run pytest                                            # tests + dataset validation
python -m http.server 8000 --directory docs              # open http://localhost:8000
```

## Layout

```text
src/normas_mx/
  clave.py       recognizes and normalizes NOM codes (PROY-NOM035ENER2024, NOM- 059-SSA1-2015...)
  clasifica.py   type of act of each note and the standards it cancels
  vigor.py       entry-into-force phrase and date computation
  catalogo.py    groups by series, orders the history and computes status
  catalogo_se.py reads the NOM records of the Catálogo Mexicano de Normas
  consulta.py    public consultation deadline of each notice
  feeds.py       Atom alert feeds per sector
  etiquetas.py   agencies, sectors and energy topics
  sidof.py       SIDOF client: sequential, retries, User-Agent
  cli.py         normas-mx build
scripts/         demo.mjs: records the README demo from the live site
schema/          JSON Schema of the catalog
data/            the catalog in JSON and CSV, the entry-into-force cache and meta.json
docs/            the GitHub Pages site and fuentes.md
tests/           tests with real DOF notes and dataset validation
```

## Known limits

- What comes from the DOF since 2025 relies on table-of-contents **titles** plus the first
  transitory article: if a standard is cancelled in the body of another without saying so in the
  title, the computation misses it (the catalog usually corrects it later).
- Before 2025, history is what each catalog record lists; it does not always include the draft or
  corrections. **[BRECHA DE DATO]**
- Business-day arithmetic ignores official holidays. **[ESTIMADO]**
- Emergency standards are assumed to last six months plus one extension. **[ESTIMADO]**
- A few catalog records mark 1999 to 2001 standards as *Pendiente* with no entry-into-force date;
  that status is kept.

## License

Code under [MIT](LICENSE). What this project adds is in the public domain
([CC0 1.0](DATA-LICENSE.md)); DOF texts are not subject to copyright; facts from the SE catalog are
published with attribution, link and consultation date. Details in
[`DATA-LICENSE.md`](DATA-LICENSE.md). Made by Benjamín Esponda García · [pivotek.mx](https://pivotek.mx).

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

**normas-mx** is an open catalog of Mexico's mandatory technical standards, the *Normas Oficiales
Mexicanas* (NOM), built from what the *Diario Oficial de la Federación* (DOF, the official federal
gazette) publishes. For each standard it gathers the life cycle: draft, response to public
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

Initial load on 14 December 2026, from the DOF table of contents of 1 January 2025 through
14 December 2026:

| | |
| --- | --- |
| Standards (series) | **110**, from 10 agencies |
| History events | **195** (159 DOF publications and 36 computed entries into force) |
| Status | 46 in force, 8 not yet in force, 44 drafts, 12 cancelled |
| With a pending draft change | 52 |
| Energy (SENER, ASEA, CNSNS, CRE and energy topics from other agencies) | **54** |
| With part of their cycle before 2025 | 46, flagged `brecha_de_dato` |

The badges above read `data/meta.json`, so they update themselves.

## Coverage: which range has a complete history

normas-mx reads the archive kept by [dof-diario](https://github.com/BEG-lag/dof-diario), which
starts on **1 January 2025**.

- **Complete history:** everything the DOF published from 1 January 2025 to the last archived
  edition (`fuente.cobertura_hasta`). A standard whose draft was published in that range has its
  whole cycle. Today 13 standards have both their draft and their final publication in the archive
  (for example NOM-035-ENER: draft on 2025-01-06, response to comments on 2025-07-16, publication
  on 2025-08-20, in force on 2026-02-16); another 22 have their final publication in the archive
  but a draft from before 2025.
- **[BRECHA DE DATO] (data gap):** anything before 2025. If a standard in force was published in
  2016 and the archive only records a 2025 amendment, its original publication and entry into force
  are not here. Each standard says so in `brecha_de_dato` and `brecha_motivo`, and the site flags
  it.
- Standards the DOF has not mentioned since 2025 are not included. The catalog is **not** yet the
  complete list of NOMs in force: it is the list of NOMs with DOF activity since 2025.

## Status rules

Applied in this order, as of the cut-off date `estatus_al` (Mexico City time):

| Status | Rule | Confidence |
| --- | --- | --- |
| **cancelada** (cancelled) | A cancellation notice after the latest final publication; or a new standard says in its title that it cancels this one ("cancela a la NOM-...") and is already in force (replacement); or an emergency standard reached six months, plus six if extended; or a draft that another draft voided. | high (notice); medium (replacement, expiry or voided draft) |
| **por_entrar_en_vigor** (not yet in force) | The latest final publication is in the archive and its entry-into-force date is after today. | high (medium if the date is estimated) |
| **vigente** (in force) | The latest final publication is already in force and nothing cancelled it. For standards older than 2025 it is enough that the DOF later records an act that presumes it is in force (amendment, correction, interpretation, extension, notice that it remains in force, a program or call that applies it, a draft amendment or cancellation) and no cancellation; it is flagged **[SUPUESTO]** (assumption). | high; medium if older than 2025 or the date is missing |
| **en_proyecto** (draft) | Only a draft, public consultation notice or response to comments, with no final publication. | high |
| **sin_determinar** (undetermined) | Mentioned, but not enough to decide. **[BRECHA DE DATO]** | low |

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

## Sources

Details, with a traffic light, in [`docs/fuentes.md`](docs/fuentes.md). In short:

- **GREEN · DOF via dof-diario:** the daily table of contents since 2025 and each note's text in
  SIDOF.
- **YELLOW · Catálogo Mexicano de Normas** (Secretaría de Economía, now on
  [PLATIICA](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/)):
  technically readable, but its terms (gob.mx's) limit downloads to personal, non-commercial use and
  forbid redistribution. So it is **not copied**: each standard only carries a search link to the
  Catálogo (`catalogo_se`) for cross-checking. Asking the Dirección General de Normas to confirm
  whether its data may be reused is pending. **[BRECHA DE DATO]**
- **RED · SINEC:** the Catálogo's former domain no longer resolves.

## Use the data

| File | What it is |
| --- | --- |
| [`data/normas.json`](data/normas.json) | The full catalog: one entry per series with status, editions and history |
| [`data/normas.csv`](data/normas.csv) | One row per standard, for spreadsheets |
| [`data/eventos.csv`](data/eventos.csv) | One row per history event |
| [`data/vigor.json`](data/vigor.json) | The entry-into-force phrase read from each publication |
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
the SIDOF note number. Events of type `entrada_en_vigor` are computed (`"derivado": true`) and their
`detalle` quotes the transitory phrase.

**Event types:** `proyecto`, `proyecto_modificacion`, `proyecto_cancelacion`,
`respuesta_comentarios`, `definitiva`, `emergencia`, `entrada_en_vigor`, `modificacion`,
`aclaracion`, `interpretacion`, `prorroga`, `aviso_vigencia`, `cancelacion`,
`cancelacion_propuesta` and `referencia` (another publication that applies or cites it).

## The site

Plain HTML, CSS and JavaScript in [`docs/`](docs), no build step and no third-party scripts. Search
by code or words (accents and case ignored), filter by **agency**, **sector** and **status**, and
open each standard's history with links to the DOF. The **energy** view summarizes the sector's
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

Even with no new notes, status is recomputed daily: a standard moves from *not yet in force* to
*in force* on its own when its date arrives.

## Run it yourself

```bash
git clone https://github.com/BEG-lag/dof-diario ../dof-diario
uv sync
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
  etiquetas.py   agencies, sectors and energy topics
  sidof.py       SIDOF client: sequential, retries, User-Agent
  cli.py         normas-mx build
schema/          JSON Schema of the catalog
data/            the catalog in JSON and CSV, the entry-into-force cache and meta.json
docs/            the GitHub Pages site and fuentes.md
tests/           tests with real DOF notes and dataset validation
```

## Known limits

- Everything comes from the table of contents **titles** plus the first transitory article. If a
  standard is cancelled in the body of another one without saying so in the title, the catalog does
  not see it.
- Business-day arithmetic ignores official holidays. **[ESTIMADO]**
- Emergency standards are assumed to last six months plus one extension; if an instrument sets a
  different term, read it. **[ESTIMADO]**
- Standards with no DOF activity since 2025 are missing. **[BRECHA DE DATO]**

## License

Code under [MIT](LICENSE). Data in the public domain ([CC0 1.0](DATA-LICENSE.md)); DOF texts are not
subject to copyright. Made by Benjamín Esponda García · [pivotek.mx](https://pivotek.mx).

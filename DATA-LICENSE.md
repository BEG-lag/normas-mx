# Data license / Licencia de los datos

## Español

### De dónde vienen los datos

Los archivos de `data/` describen las Normas Oficiales Mexicanas y lo que el Diario Oficial de la
Federación (DOF) publicó sobre ellas: claves, títulos, fechas, dependencias, estado, ligas y la
frase de entrada en vigor citada de cada norma. Vienen de dos fuentes públicas:

1. **El DOF**, a través del servicio público SIDOF de la Secretaría de Gobernación y del archivo de
   [dof-diario](https://github.com/BEG-lag/dof-diario) (desde el 1 de enero de 2025).
2. **El Catálogo Mexicano de Normas** de la Secretaría de Economía, en
   [PLATIICA](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/), para lo
   anterior a 2025 y para el estado oficial de cada norma. Archivo: `data/catalogo_se.json`.

### Fundamento para reutilizarlos

Es la interpretación del autor y **no constituye opinión legal**; los puntos marcados deben
validarse con la autoridad competente.

- **Textos oficiales sin derecho de autor.** El artículo 14, fracción VIII, de la Ley Federal del
  Derecho de Autor (LFDA) excluye de la protección los textos legislativos, reglamentarios,
  administrativos y judiciales. Las NOM son disposiciones administrativas publicadas en el DOF, y
  su clave, título, fechas de publicación y de entrada en vigor, estado y cancelaciones son parte
  de esos textos o hechos que se desprenden de ellos.
- **Hechos, no obras.** Lo que se toma son datos aislados (una clave, una fecha, un estado, una
  liga). La protección del derecho de autor recae en obras, no en hechos.
- **Información pública.** El artículo 6, apartado A, de la Constitución establece que toda la
  información en posesión de las autoridades federales es pública y se rige por el principio de
  máxima publicidad. El Catálogo es información que genera y difunde una autoridad federal.
- **Términos de gob.mx.** PLATIICA remite a los términos de gob.mx. Su sección de propiedad
  intelectual dice que la información del portal es pública salvo que se indique lo contrario y pide
  a quien la reproduzca o procese citar la dirección electrónica y la fecha de consulta. normas-mx
  lo cumple en cada dato: cada norma trae la liga a su ficha (`catalogo_se.ficha`) y la fecha de
  consulta (`catalogo_se.consultado`), y cada evento dice de qué fuente salió (`fuente`). Otra
  cláusula de esos términos limita la descarga a uso personal y no comercial; el autor entiende que
  una condición de uso de un portal no puede restringir la difusión de información que la
  Constitución declara pública ni crear derechos sobre textos que la LFDA excluye.
  **[Validar con la Secretaría de Economía.]**
- **Bases de datos (art. 108 LFDA).** Una base de datos no original queda protegida para su uso
  exclusivo por quien la elaboró durante cinco años. Para reducir ese riesgo, normas-mx no
  reproduce el Catálogo como base: toma hechos de cada ficha, los reorganiza en su propio esquema
  por serie, los combina con el DOF y con su propio cálculo de estatus, y deja fuera todo lo que no
  es un hecho sobre una NOM (textos, concordancia, bibliografía, PDF, Normas Mexicanas). Queda por
  validar si el artículo 108 alcanza a una compilación de actos del DOF hecha por una autoridad.
  **[Validar con la autoridad competente.]**
- **Sin daño al servicio.** El Catálogo se lee una vez por semana desde su API pública, una página
  a la vez con pausa, sin cuenta ni token y sin tocar lo que `robots.txt` excluye.

Para que la Dirección General de Normas confirme la reutilización hay un borrador de escrito en
[`docs/solicitud-dgn.md`](docs/solicitud-dgn.md). Por decisión del autor (14-12-2026) queda guardado y se
presentará si la Secretaría objeta o si hace falta su confirmación.

### Licencia

- **Lo que agrega este proyecto** (la agrupación por serie, la clasificación de eventos, el estatus
  y las fechas calculadas, el esquema y las estadísticas): el autor lo dedica al dominio público
  bajo [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).
- **Los hechos del DOF**: no son objeto de derecho de autor; úsalos libremente.
- **Los hechos del Catálogo Mexicano de Normas**: se publican con atribución a la Secretaría de
  Economía, con su liga y su fecha de consulta, sin reclamar ningún derecho sobre ellos. Si los
  reutilizas, conserva la cita (fuente, liga y fecha de consulta).

### Retiro

Si la Secretaría de Economía o cualquier autoridad pide retirar datos de su fuente, se retiran del
repositorio y del sitio. Escribe en
[github.com/BEG-lag/normas-mx/issues](https://github.com/BEG-lag/normas-mx/issues).

La única versión con validez oficial de una norma es la publicada en el DOF, en
[dof.gob.mx](https://dof.gob.mx). El código se publica bajo la [licencia MIT](LICENSE).

## English

The files in `data/` describe Mexico's Normas Oficiales Mexicanas and what the Diario Oficial de la
Federación (DOF) published about them. They come from two public sources: the DOF (through the
public SIDOF service and [dof-diario](https://github.com/BEG-lag/dof-diario), since 1 January 2025)
and the Secretaría de Economía's Catálogo Mexicano de Normas
([PLATIICA](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/)), for
earlier history and each standard's official status (`data/catalogo_se.json`).

**Basis for reuse** (the author's reading, not legal advice; to be confirmed with the authority):
article 14, fraction VIII, of the Ley Federal del Derecho de Autor excludes legislative,
regulatory, administrative and judicial texts from copyright; only isolated facts are taken (codes,
dates, status, links), and facts are not works; article 6 of the Constitution makes information held
by federal authorities public under the principle of maximum disclosure; and the gob.mx terms ask
whoever reproduces its information to cite the address and consultation date, which every record
does (`catalogo_se.ficha`, `catalogo_se.consultado`, and `fuente` on each event). To stay clear of
article 108 (non-original databases), the Catálogo is not reproduced as a database: only facts about
NOMs are taken, reorganized in this project's own schema and combined with the DOF; texts,
bibliographies, PDFs and voluntary standards (NMX) are left out. The Catálogo is read once a week
through its public API with pauses.

**License.** What this project adds (series grouping, event classification, computed status and
dates, schema, statistics) is dedicated to the public domain under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). DOF facts are not subject to
copyright. Facts from the Catálogo are published with attribution to the Secretaría de Economía,
with their link and consultation date, claiming no rights over them; keep that citation if you reuse
them.

**Takedown.** If the Secretaría de Economía or any authority asks to remove data from its source, it
will be removed. Open an issue at
[github.com/BEG-lag/normas-mx/issues](https://github.com/BEG-lag/normas-mx/issues).

The only authoritative version of a standard is the one published in the DOF at
[dof.gob.mx](https://dof.gob.mx). The code is released under the [MIT License](LICENSE).

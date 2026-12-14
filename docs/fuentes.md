# Fuentes revisadas

Revisión hecha el **14 de diciembre de 2026**, antes de escribir el código, para decidir qué
fuentes oficiales se pueden usar de forma automática y cuáles solo se enlazan. Peticiones `GET`
con `curl` y con el cliente del proyecto (`httpx`), User-Agent
`normas-mx/0.1 (+https://github.com/BEG-lag/normas-mx)`, una petición a la vez, al menos un
segundo entre peticiones al mismo servidor y revisión previa de `robots.txt`. No se creó ninguna
cuenta, no se resolvió ningún CAPTCHA y no se usó ninguna API que pida token.

> Esta revisión de términos de uso es una lectura técnica del proyecto, no constituye opinión
> legal. Lo que se anota como pendiente debe validarse con la autoridad que publica cada fuente.

**Semáforo.**

- **VERDE**: se usa de forma automática.
- **AMARILLO**: se puede consultar, pero sus términos o su formato no permiten republicar su
  contenido; solo se enlaza.
- **ROJO**: no responde o no se puede usar.

## Resumen

| Semáforo | Fuente | Emisor | Uso en normas-mx |
| --- | --- | --- | --- |
| VERDE | Sumario diario del DOF, ya archivado en [dof-diario](https://github.com/BEG-lag/dof-diario) | Segob (SIDOF) | Desde 2025: cada nota que menciona una NOM |
| VERDE | Texto de cada nota, API de SIDOF (`/notas/nota/{id}`) | Segob (SIDOF) | Publicaciones definitivas, de emergencia y modificaciones: frase de entrada en vigor; proyectos: plazo de consulta pública |
| VERDE (con reserva) | Catálogo Mexicano de Normas en PLATIICA (`platiica.economia.gob.mx/normalizacion/`) | Secretaría de Economía | Cada semana: hechos de cada ficha de NOM (estado, fechas, publicaciones con liga al DOF, claves canceladas), con liga y fecha de consulta |
| ROJO | SINEC (`www.sinec.gob.mx`), sede anterior del Catálogo | Secretaría de Economía | No se usa: el dominio no resuelve (`NXDOMAIN`) |

## Detalle por fuente

### VERDE · Sumario del DOF (dof-diario)

`dof-diario` archiva el sumario de cada edición del DOF desde el **1 de enero de 2025** a partir de
la API pública de SIDOF y se actualiza dos veces al día. normas-mx no vuelve a pedir el sumario a
SIDOF: lee el clon de `dof-diario` (en GitHub Actions, con un `checkout` del repositorio público).
Los textos legislativos, reglamentarios y administrativos no son objeto de protección del derecho de
autor (artículo 14, fracción VIII, de la Ley Federal del Derecho de Autor), según la misma lectura
que usa `dof-diario` en su [DATA-LICENSE](https://github.com/BEG-lag/dof-diario/blob/main/DATA-LICENSE.md).

**Cobertura.** Desde el 1 de enero de 2025 hasta la última edición archivada
(`fuente.cobertura_hasta` en `data/meta.json`), cada nota del DOF que menciona una NOM. Lo anterior
viene del Catálogo de la Secretaría de Economía (abajo); lo que ninguna de las dos fuentes trae es
**[BRECHA DE DATO]** y cada norma lo dice en `brecha_de_dato` y `brecha_motivo`.

### VERDE · Texto de la nota (SIDOF `/notas/nota/{id}`)

El sumario solo trae títulos. Para saber cuándo entra en vigor una norma hay que leer su primer
transitorio, así que el robot pide el texto completo de cada publicación definitiva, de emergencia o
modificación **una sola vez** y guarda la frase en `data/vigor.json`. La primera carga leyó 37
textos; después solo se leen los nuevos (unos pocos al mes). Una nota (NOM-005-STPS-2025) no trae
texto en SIDOF sino un archivo descargable; su fecha de entrada en vigor queda como
[BRECHA DE DATO].

De los proyectos y avisos de consulta pública se lee, también una sola vez, el plazo para comentar
("dentro de los 60 días naturales contados a partir de...") y se guarda en `data/consulta.json`. La
primera carga leyó 64 avisos y encontró el plazo en 63; uno no trae texto en SIDOF.

Cálculo comprobado contra la ficha oficial del Catálogo: NOM-035-ENER-2025, publicada el 20 de
agosto de 2025 con 180 días naturales, entra en vigor el 16 de febrero de 2026 según el Catálogo, la
misma fecha que calcula normas-mx.

### VERDE (con reserva) · Catálogo Mexicano de Normas (PLATIICA, Secretaría de Economía)

El Catálogo Mexicano de Normas dejó de estar en SINEC y hoy vive en la plataforma PLATIICA de la
Secretaría de Economía:
[platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/).

**Qué hay.** Una ficha por norma (5,301 entradas entre NOM y NMX el 14-12-2026; 826 son NOM) con
clave, título, estado, fecha de publicación, fecha de entrada en vigor, dependencia, comité, el
historial de publicaciones con su liga al DOF y las claves que cada norma canceló. El sitio es
WordPress y su API REST pública (`/normalizacion/wp-json/wp/v2/posts`) devuelve las fichas sin
cuenta; `robots.txt` solo excluye `/wp-admin/`.

**Términos.** PLATIICA remite a los [términos y condiciones de gob.mx](https://www.gob.mx/terminos),
que tienen dos cláusulas que apuntan en sentidos distintos:

1. La sección de obligaciones del usuario autoriza ver y descargar los materiales "solamente para
   su uso personal y no para un uso comercial", y prohíbe reproducirlos, mostrarlos públicamente o
   distribuirlos con algún propósito público o comercial.
2. La sección de propiedad intelectual dice que la información de gob.mx "es pública a menos que
   se indique lo contrario" y pide a quien la reproduzca o procese citar la dirección electrónica y
   la fecha de consulta.

**Decisión (BEG, 14-12-2026): se integra.** El 14-12-2026 se cambió el primer criterio (solo
enlazar) por integrar los datos con estas medidas, que buscan quedar dentro de la segunda cláusula
y fuera del alcance de las restricciones; el fundamento completo está en
[`DATA-LICENSE.md`](../DATA-LICENSE.md):

- **Solo hechos de NOM.** Clave, título, estado, fechas, dependencia, comité, producto, las
  publicaciones del historial (título y liga al DOF) y las claves canceladas. Nunca el texto de una
  norma, la concordancia internacional, la bibliografía, los PDF que aloja la Secretaría ni nada de
  las Normas Mexicanas (NMX), que pueden tener derechos de los organismos que las elaboran.
- **Cita en cada dato.** Cada norma lleva la liga a su ficha (`catalogo_se.ficha`) y la fecha de
  consulta (`catalogo_se.consultado`); cada evento dice si vino del DOF archivado o del Catálogo
  (`fuente`).
- **Verificable en el DOF.** Lo que se toma del historial son publicaciones del DOF con su liga
  oficial; el Catálogo sirve como índice de ellas.
- **Sin carga para el servidor.** Una lectura por semana, una página de 100 fichas a la vez con 1.5
  segundos entre páginas (54 peticiones), User-Agent que identifica al proyecto, sin cuenta ni
  token, nada que `robots.txt` excluya.
- **Retiro a petición.** Si la Secretaría pide quitar sus datos, se retiran (ver `DATA-LICENSE.md`).

**Reserva.** Queda por validar si el artículo 108 de la Ley Federal del Derecho de Autor (bases de
datos no originales) alcanza a una compilación de actos publicados en el DOF que hace una autoridad.
El escrito para pedir a la Dirección General de Normas que confirme la reutilización está guardado
en [`solicitud-dgn.md`](solicitud-dgn.md), sin presentar por decisión de BEG. Este documento no constituye opinión legal.

**Calidad de los datos.** Cinco ligas del historial traen la fecha vacía `31/12/1969` y se
descartan; 22 fichas no traen fecha de publicación (se usa la fecha de su liga al DOF cuando la
hay) y 4 no traen ningún dato fechado, así que no entran. Siete claves aparecen dos veces; se
conserva la ficha modificada más recientemente.

### ROJO · SINEC

`www.sinec.gob.mx` y `sinec.gob.mx` no resuelven en DNS (`NXDOMAIN`) el 14-12-2026. Varias páginas
de gob.mx todavía lo citan como sede del Catálogo.

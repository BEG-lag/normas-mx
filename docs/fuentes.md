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
| VERDE | Sumario diario del DOF, ya archivado en [dof-diario](https://github.com/BEG-lag/dof-diario) | Segob (SIDOF) | Base del catálogo: cada nota que menciona una NOM |
| VERDE | Texto de cada nota, API de SIDOF (`/notas/nota/{id}`) | Segob (SIDOF) | Solo publicaciones definitivas, de emergencia y modificaciones: se lee la frase de entrada en vigor |
| AMARILLO | Catálogo Mexicano de Normas en PLATIICA (`platiica.economia.gob.mx/normalizacion/`) | Secretaría de Economía | Liga de búsqueda por norma; no se descarga ni se republica |
| ROJO | SINEC (`www.sinec.gob.mx`), sede anterior del Catálogo | Secretaría de Economía | No se usa: el dominio no resuelve (`NXDOMAIN`) |

## Detalle por fuente

### VERDE · Sumario del DOF (dof-diario)

`dof-diario` archiva el sumario de cada edición del DOF desde el **1 de enero de 2025** a partir de
la API pública de SIDOF y se actualiza dos veces al día. normas-mx no vuelve a pedir el sumario a
SIDOF: lee el clon de `dof-diario` (en GitHub Actions, con un `checkout` del repositorio público).
Los textos legislativos, reglamentarios y administrativos no son objeto de protección del derecho de
autor (artículo 14, fracción VIII, de la Ley Federal del Derecho de Autor), según la misma lectura
que usa `dof-diario` en su [DATA-LICENSE](https://github.com/BEG-lag/dof-diario/blob/main/DATA-LICENSE.md).

**Cobertura.** Con historial completo: todo lo publicado del 1 de enero de 2025 a la fecha de la
última edición archivada (`fuente.cobertura_hasta` en `data/meta.json`). Lo publicado antes, es
decir, el proyecto, la publicación y la entrada en vigor de cualquier norma anterior a 2025, es
**[BRECHA DE DATO]**; cada norma afectada lo dice en `brecha_de_dato` y `brecha_motivo`.

### VERDE · Texto de la nota (SIDOF `/notas/nota/{id}`)

El sumario solo trae títulos. Para saber cuándo entra en vigor una norma hay que leer su primer
transitorio, así que el robot pide el texto completo de cada publicación definitiva, de emergencia o
modificación **una sola vez** y guarda la frase en `data/vigor.json`. La primera carga leyó 37
textos; después solo se leen los nuevos (unos pocos al mes). Una nota (NOM-005-STPS-2025) no trae
texto en SIDOF sino un archivo descargable; su fecha de entrada en vigor queda como
[BRECHA DE DATO].

Cálculo comprobado contra la ficha oficial del Catálogo: NOM-035-ENER-2025, publicada el 20 de
agosto de 2025 con 180 días naturales, entra en vigor el 16 de febrero de 2026 según el Catálogo, la
misma fecha que calcula normas-mx.

### AMARILLO · Catálogo Mexicano de Normas (PLATIICA, Secretaría de Economía)

El Catálogo Mexicano de Normas dejó de estar en SINEC y hoy vive en la plataforma PLATIICA de la
Secretaría de Economía:
[platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/](https://platiica.economia.gob.mx/normalizacion/catalogo-mexicano-de-normas/).

**Qué hay.** Una ficha por norma (5,301 entradas entre NOM y NMX el 14-12-2026) con clave, título,
estado, fecha de publicación, fecha de entrada en vigor, dependencia y comité. Técnicamente es
legible: el sitio es WordPress y su API REST pública (`/normalizacion/wp-json/wp/v2/posts`) devuelve
las fichas sin cuenta, y `robots.txt` solo excluye `/wp-admin/`.

**Términos.** PLATIICA no publica términos propios; su pie de página remite a los
[términos y condiciones de gob.mx](https://www.gob.mx/terminos). Ese texto tiene dos cláusulas que
apuntan en sentidos distintos:

1. La sección de obligaciones del usuario autoriza ver y descargar los materiales "solamente para
   su uso personal y no para un uso comercial", y prohíbe reproducirlos, mostrarlos públicamente o
   distribuirlos con algún propósito público o comercial.
2. La sección de propiedad intelectual dice que la información de gob.mx "es pública a menos que
   se indique lo contrario" y pide a quien la reproduzca o procese citar la dirección electrónica y
   la fecha de consulta.

**Decisión.** Republicar el Catálogo (descargarlo y redistribuirlo en un repositorio público) choca
con la primera cláusula, y el Catálogo no está publicado con una licencia de datos abiertos (no
aparece en datos.gob.mx con Licencia de Libre Uso MX). Mientras eso no se aclare, normas-mx **no
descarga ni republica** el Catálogo: cada norma lleva solo una liga de búsqueda
(`catalogo_se`, por ejemplo
`https://platiica.economia.gob.mx/normalizacion/?s=NOM-035-ENER`) para que quien consulta
compare el estatus calculado con la ficha oficial. Enlazar no reproduce contenido.

**Pendiente.** [BRECHA DE DATO] Pedir a la Dirección General de Normas de la Secretaría de Economía
que confirme si los datos del Catálogo pueden reutilizarse con atribución (o que los publique en
datos.gob.mx). Si lo autoriza, el Catálogo daría el estado y la fecha de entrada en vigor de las
normas anteriores a 2025, que hoy son la principal brecha del proyecto. Debe validarse con la
propia Secretaría; este documento no constituye opinión legal.

### ROJO · SINEC

`www.sinec.gob.mx` y `sinec.gob.mx` no resuelven en DNS (`NXDOMAIN`) el 14-12-2026. Varias páginas
de gob.mx todavía lo citan como sede del Catálogo.

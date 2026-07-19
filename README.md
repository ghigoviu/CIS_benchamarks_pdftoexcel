# CIS PDF Reader

Herramienta para convertir manuales de CIS Benchmarks en PDF a formato CSV/Excel estructurado.

## Descripción

Este proyecto automatiza la extracción y conversión de directivas de configuración de seguridad desde documentos PDF de CIS Benchmarks (Windows 11, por ejemplo) a un archivo CSV que puede ser abierto fácilmente en Excel.

La herramienta procesa el PDF en tres etapas:
1. **Eliminación de páginas**: Remueve portadas, apéndices y secciones no relevantes
2. **Conversión PDF → HTML**: Extrae el contenido del PDF preservando la estructura
3. **Parsing HTML → CSV**: Organiza las directivas en columnas estructuradas

## Características

- Extrae directivas de seguridad con sus metadatos completos
- Genera columnas organizadas: Título, Aplicabilidad, Descripción, Justificación, Impacto, Auditoría, Remediación, Valor Predeterminado
- Limpia automáticamente artefactos de conversión (estilos, numeraciones de página)
- Combina párrafos fragmentados por cambios de página
- Exporta a CSV con codificación UTF-8 compatible con Excel

## Requisitos

- Python 3.8+
- Dependencias (ver `requirements.txt`):
  - `PyMuPDF` (fitz): Procesamiento de PDF
  - `BeautifulSoup4`: Parsing y limpieza de HTML

## Instalación

```bash
# Clonar o descargar el proyecto
cd cis_pdfreader

# Crear entorno virtual (recomendado)
python -m venv .venv
.venv\Scripts\activate  # En Windows

# Instalar dependencias
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

El script procesa el PDF configurado internamente y genera un archivo CSV con las directivas extraídas.

### Personalización

Para procesar un PDF diferente, modifica en `main.py`:

```python
delete_pages(
    "./resources/TU_PDF_ORIGINAL.pdf",
    "./resources/TU_PDF_PROCESADO.pdf",
    start=0,      # Primera página a eliminar
    end=40        # Última página a eliminar
)

convertir_pdf_a_html("./resources/TU_PDF_PROCESADO.pdf", "./resources/OUTPUT.html")
convertir_html_benchmark_a_csv("./resources/OUTPUT.html", "./resources/OUTPUT.csv")
```

## Estructura del Proyecto

```
cis_pdfreader/
├── main.py                    # Orquestador principal
├── delete_pages.py            # Eliminación de páginas innecesarias
├── pdf_tohtml.py              # Conversión PDF → HTML + limpieza
├── convert_html_csv.py        # Parsing HTML → CSV
├── resources/                 # Archivos de entrada/salida
│   ├── CIS_Win11_covercropped.pdf
│   ├── Windows11_CIS.html
│   └── cis_benchmark_Win11.csv
└── README.md
```

## Archivos Clave

### `main.py`
Flujo integrado que ejecuta todas las etapas de conversión en secuencia.

### `delete_pages.py`
Elimina rangos de páginas del PDF. Útil para remover portadas y apéndices que no contienen directivas.

### `pdf_tohtml.py`
- **`convertir_pdf_a_html()`**: Convierte el PDF a HTML preservando estructura
- **`limpiar_archivo_html_pdf()`**: Limpia estilos, numeraciones de página y combina párrafos fragmentados

### `convert_html_csv.py`
Parser inteligente que:
- Identifica títulos de directivas (ej: "1.1.3 (L1) ...")
- Detecta cabeceras de sección (Description, Audit, Remediation, etc.)
- Acumula texto en la columna correspondiente
- Exporta a CSV compatible con Excel

## Salida

El archivo CSV generado contiene las siguientes columnas:

| Columna | Descripción |
|---------|------------|
| **Title** | Identificador y nombre de la directiva (ej: "1.1.3 Ensure...") |
| **Profile applicability** | Perfiles a los que aplica (L1, L2) |
| **Description** | Descripción detallada de la directiva |
| **Rationale** | Justificación de seguridad |
| **Impact** | Impacto de la implementación |
| **Audit** | Procedimiento de auditoría |
| **Remediation** | Pasos para remediar |
| **Default Value** | Valor predeterminado del sistema |

## Notas

- El archivo CSV se codifica en UTF-8-SIG para que Excel en Windows abra correctamente los caracteres acentuados
- Si tu Excel está configurado en español, puedes cambiar el delimitador de `,` a `;` en `convert_html_csv.py`
- El proceso es determinístico: misma entrada produce mismo resultado

## Licencia

Uso personal/interno.

## Contacto

Para problemas o mejoras, contactar al desarrollador del proyecto.
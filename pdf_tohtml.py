import fitz
import re
from bs4 import BeautifulSoup
import os


def convertir_pdf_a_html(ruta_pdf, ruta_html):
    # 1. Abrir el documento PDF
    doc = fitz.open(ruta_pdf)

    # 2. Iniciar la estructura HTML básica
    html_content = [
        "<!DOCTYPE html>",
        "<html>",
        "<head><meta charset='UTF-8'><title>PDF Convertido</title></head>",
        "<body>"
    ]

    # 3. Iterar sobre cada página
    for pagina_num in range(len(doc)):
        pagina = doc[pagina_num]

        # Opcional: Envolver contenido para asegurar consistencia
        pagina.wrap_contents()

        # Extraer contenido como HTML
        # Esto incluye texto con etiquetas <p>, <b>, etc., e imágenes en base64
        html_pagina = pagina.get_text("html")

        # Añadir al contenido global
        # html_content.append(f"<div id='page-{pagina_num + 1}' class='page'>")
        html_content.append(html_pagina)
        # html_content.append("</div>")
        # html_content.append("<hr>")  # Separador opcional entre páginas

    # 4. Cerrar etiquetas HTML
    html_content.append("</body>")
    html_content.append("</html>")

    # 5. Escribir en el archivo de salida
    with open(ruta_html, "w", encoding="utf-8") as f:
        f.write("\n".join(html_content))

    doc.close()
    print(f"Conversión completada: {ruta_html}")


def obtener_estructura_y_hoja(elemento):
    """
    Recorre un elemento HTML hacia su interior mientras solo tenga un único hijo
    que sea una etiqueta (ignorando espacios en blanco o saltos de línea).

    Retorna:
    - Una lista (tupla) que representa el 'camino' de etiquetas con sus estilos.
    - El nodo hoja (último contenedor) donde reside el texto real.
    """
    camino = []
    actual = elemento

    while True:
        # Extraer solo los hijos que son etiquetas reales (ignorar NavigableStrings de texto aquí)
        hijos_tags = [h for h in actual.children if h.name is not None]

        # Si tiene exactamente un hijo etiqueta, seguimos bajando por la jerarquía
        if len(hijos_tags) == 1:
            hijo = hijos_tags[0]
            # Normalizamos los atributos del hijo para compararlos de manera confiable
            # Excluimos 'style' de los atributos base ya que lo comparamos por separado
            attrs_clave = tuple(sorted((k, v) for k, v in hijo.attrs.items() if k != 'style'))
            estilo = hijo.get('style', '').strip().replace(' ', '')

            # Guardamos la firma del nodo actual: (nombre_etiqueta, otros_atributos, estilo_normalizado)
            camino.append((hijo.name, attrs_clave, estilo))
            actual = hijo
        else:
            # Si tiene cero o más de un hijo etiqueta, hemos llegado al nivel de la hoja de texto
            break

    return tuple(camino), actual

def limpiar_archivo_html_pdf(ruta_entrada, ruta_salida):
    """
    Lee un archivo HTML, elimina parámetros de posicionamiento absolutos,
    elimina numeraciones de página recurrentes,
    fusiona elementos consecutivos idénticos con anidación compleja y guarda el resultado.
    """
    if not os.path.exists(ruta_entrada):
        print(f"❌ Error: El archivo de origen '{ruta_entrada}' no existe.")
        return False

    print(f"Leyendo archivo: '{ruta_entrada}'...")
    with open(ruta_entrada, 'r', encoding='utf-8') as f:
        html_content = f.read()

    html_procesado = html_content.replace('<div id="page0" style="width:612.0pt;height:792.0pt">','<div>')
    html_procesado = html_procesado.replace('<b><span style="font-family:Arial,sans-serif;font-size:12.0pt;color:#2e3640"> </span></b>','')
    html_procesado = html_procesado.replace('<p style="line-height:12.0pt"><span style="font-family:Arial,sans-serif;font-size:12.0pt;color:#000000"> </span></p>','')
    html_procesado = html_procesado.replace('<p style="line-height:12.0pt"></p>','')
    html_procesado = html_procesado.replace('\n\n\n\n', '\n')
    html_procesado = html_procesado.replace('\n\n\n',  '\n')
    html_procesado = html_procesado.replace('\n\n',  '\n')

    soup = BeautifulSoup(html_procesado, 'html.parser')

    # Expresión regular para capturar "Page " seguido de cualquier número de hasta 4 dígitos (0-2000)
    patron_pagina = re.compile(r'^\s*Page\s+\d{1,4}\s*$', re.IGNORECASE)

    for p in soup.find_all('p'):
        estilo_p = p.get('style', '').strip().replace(' ', '')
        # Verificamos si coincide con el line-height específico de la paginación
        if estilo_p == 'line-height:10.0pt':
            span = p.find('span')
            if span:
                estilo_span = span.get('style', '').strip().replace(' ', '')
                # Verificamos si el span de paginación tiene la fuente y el color esperados
                if estilo_span == 'font-family:Arial,sans-serif;font-size:10.0pt;color:#000000':
                    texto_interno = span.get_text()
                    if patron_pagina.match(texto_interno):
                        p.decompose()  # Remueve por completo la etiqueta del árbol HTML

    # Obtenemos la lista fresca de etiquetas <p> después de limpiar estilos y numeraciones
    p_tags = soup.find_all('p')
    for p in p_tags:
        if p.get('style'):
            # Regex robusta para limpiar cualquier variante de 'top: ...;' y 'left: ...;'
            style_limpio = re.sub(r'\b(top|left)\s*:\s*[^;]+;?', '', p['style'])
            # Limpiamos espacios y puntos y comas sobrantes
            style_limpio = style_limpio.strip().strip(';')
            if style_limpio:
                p['style'] = style_limpio
            else:
                del p['style']

    # Obtenemos la lista fresca de etiquetas <p> después de limpiar estilos
    parrafos = soup.find_all('p')

    # Iteramos desde el final hacia el principio para evitar conflictos de índice al eliminar nodos
    for i in range(len(parrafos) - 1, 0, -1):
        actual = parrafos[i]
        anterior = parrafos[i - 1]

        # 1. Comprobar si el estilo de la etiqueta <p> contenedora es idéntico
        estilo_p_actual = actual.get('style', '').strip().replace(' ', '')
        estilo_p_anterior = anterior.get('style', '').strip().replace(' ', '')

        if estilo_p_actual != estilo_p_anterior:
            continue

        # 2. Comprobar si la jerarquía interna de etiquetas (ej. <i> -> <span>) coincide exactamente
        camino_actual, hoja_actual = obtener_estructura_y_hoja(actual)
        camino_anterior, hoja_anterior = obtener_estructura_y_hoja(anterior)

        if camino_actual == camino_anterior:
            # Las estructuras coinciden perfectamente, procedemos a unificar el texto
            texto_actual = hoja_actual.string or ""
            texto_anterior = hoja_anterior.string or ""

            # Gestionamos el espaciado para que no se junten las palabras de forma tosca
            necesita_espacio = False
            if texto_anterior and texto_actual:
                if not texto_anterior.endswith(" ") and not texto_actual.startswith(" "):
                    necesita_espacio = True

            # Unimos los textos en la hoja del párrafo anterior
            nuevo_texto = texto_anterior + (" " if necesita_espacio else "") + texto_actual
            hoja_anterior.string = nuevo_texto

            # Eliminamos el párrafo duplicado que acabamos de absorber
            actual.decompose()

    html_procesado = str(soup)
    html_procesado = html_procesado.replace('<div id="page0" style="width:612.0pt;height:792.0pt">',
    '<div>').replace('<b><span style="font-family:Arial,sans-serif;font-size:12.0pt;color:#2e3640"> </span></b>',
    '').replace('<p style="line-height:12.0pt"><span style="font-family:Arial,sans-serif;font-size:12.0pt;color:#000000"> </span></p>',
    '').replace('<p style="line-height:12.0pt"></p>',
    '').replace('<span style="font-family:Arial,sans-serif;font-size:12.0pt;color:#000000">',
    '<span class="paragraph">').replace('<span style="font-family:Arial,sans-serif;font-size:16.0pt;color:#2e3640">',
    '<span class="config-title">').replace('<span class="paragraph"> </span>',
    '').replace('<p style="line-height:14.0pt"></p>',
    '').replace('<p style="line-height:12.0pt"><span class="paragraph">    </span></p>', '').replace('\n\n\n\n',
    '\n').replace('\n\n\n', '\n').replace('\n\n',
    '\n').replace('<span style="font-family:SymbolMT,sans-serif;font-size:12.0pt;color:#000000">•</span>',
    '').replace('<b><span style="font-family:Times New Roman,serif;font-size:12.0pt;color:#000000"> </span></b>', '')

    with open(ruta_salida, 'w', encoding='utf-8') as f:
        # Guardamos el HTML de forma limpia convirtiendo el soup a string
        f.write(str(html_procesado))

    print("¡Proceso completado con éxito!")
    return True

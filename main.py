from convert_html_csv import convertir_html_benchmark_a_csv
import os
from delete_pages import delete_pages
from pdf_tohtml import convertir_pdf_a_html, limpiar_archivo_html_pdf

if __name__ == "__main__":
    # --- PRUEBA INTEGRADA CON EL INPUT DEL USUARIO ---
    # Crearemos un archivo HTML temporal para simular la ejecución local de tu requerimiento

    delete_pages("./resources/CIS_Microsoft_Windows_Server_2022_Benchmark_v4.0.0.pdf",
                 r"./resources/CIS_Win2022_covercropped.pdf", start=0, end=40)

    convertir_pdf_a_html("./resources/CIS_Win2022_covercropped.pdf",
                         "./resources/Windows2022_CIS.html")

    # Define aquí tus propias rutas de tu computadora
    archivo_origen = "./resources/Windows2022_CIS.html"
    archivo_destino = "./resources/Windows2022_CIS.html"

    # Ejecución de la función
    limpiar_archivo_html_pdf(archivo_origen, archivo_destino)
    html_input = './resources/Windows2022_CIS.html'
    archivo_csv_temp = "./resources/cis_benchmark_Win2022.csv"

    # Ejecutamos el parser
    print("--- INICIANDO ANALISIS DE PRUEBA LOCAL ---")
    convertir_html_benchmark_a_csv(html_input, archivo_csv_temp)

    # Leemos la salida para verificar en terminal
    if os.path.exists(archivo_csv_temp):
        print("\n=== CONTENIDO DEL CSV GENERADO (MUESTRA) ===")
        with open(archivo_csv_temp, 'r', encoding='utf-8') as f:
            print(f.read())

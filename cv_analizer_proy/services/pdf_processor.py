from io import BytesIO
from typing import BinaryIO
import PyPDF2


def extraer_texto_pdf(archivo_pdf: BinaryIO) -> str:
    """Extrae todo el texto legible de un archivo PDF página por página.

    Lee el flujo de bytes de un archivo PDF, extrae el contenido textual de cada
    página que no esté vacía y lo concatena agregando un encabezado identificador
    para cada una.

    Args:
        archivo_pdf (BinaryIO): Objeto tipo archivo (file-like object) abierto en
            modo lectura binaria (ej. un archivo subido en Flask/FastAPI o abierto
            con `open("archivo.pdf", "rb")`).

    Returns:
        str: El texto extraído formateado con separadores por página. En caso de que
            el documento no contenga texto extraíble (por ejemplo, si es un PDF
            escaneado como imagen) o ocurra un fallo de lectura, devuelve una cadena
            con la descripción del error.

    Example:
        >>> with open("documento.pdf", "rb") as f:
        ...     contenido = extraer_texto_pdf(f)
        >>> print(contenido)
    """
    try:
        # Carga los bytes del archivo en memoria para que PyPDF2 pueda leerlos
        pdf_reader = PyPDF2.PdfReader(BytesIO(archivo_pdf.read()))
        texto_completo = ""

        # Itera sobre cada página comenzando la numeración en 1
        for numero_pagina, pagina in enumerate(pdf_reader.pages, 1):
            texto_pagina = pagina.extract_text()
            
            # Solo agrega la página si contiene texto real (ignora páginas en blanco)
            if texto_pagina and texto_pagina.strip():
                texto_completo += f"\n--- PÁGINA {numero_pagina} ---\n"
                texto_completo += texto_pagina + "\n"
        
        texto_completo = texto_completo.strip()

        # Valida si se logró extraer algún contenido en todo el documento
        if not texto_completo:
            return "Error: El PDF parece estar vacío o contener solo imágenes."
        
        return texto_completo
    
    except Exception as e:
        return f"Error al procesar el archivo PDF: {str(e)}"

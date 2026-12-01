import json
import re
from langchain_core.runnables import RunnableLambda
from langchain_google_genai import ChatGoogleGenerativeAI

# 1. Configuración del modelo (Adaptado a Gemini gratis)
# ¿Por qué usamos temperature=0 para análisis de sentimientos?
# Porque queremos respuestas deterministas, consistentes y objetivas, no creatividad. 
# Si analizas la misma reseña 10 veces con temperatura alta, podría clasificarla distinto cada vez; en 0, 
# el modelo siempre elige la opción más probable.
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    thinking_level="minimal"
)

# Función auxiliar para extraer texto limpio de Gemini
def extraer_texto(response):
    if isinstance(response.content, list):
        return "".join(
            bloque.get("text", "") for bloque in response.content if isinstance(bloque, dict)
        )
    return str(response.content)

# 2. Preprocesador de Texto
def preprocess_text(text):
    """Limpia el texto eliminando espacios extras y limitando longitud"""
    return text.strip()[:500]

preprocessor = RunnableLambda(preprocess_text)

# 3. Generador de Resúmenes (Con el prompt mejorado del Reto)
def generate_summary(text):
    """Genera un resumen conciso del texto"""
    prompt = f"Resume la idea principal del siguiente texto en una sola oración objetiva de máximo 15 palabras: {text}"
    response = llm.invoke(prompt)
    return extraer_texto(response).strip()

# 4. Analizador de Sentimientos
def analyze_sentiment(text):
    """Analiza el sentimiento y devuelve resultado estructurado"""
    prompt = f"""Analiza el sentimiento del siguiente texto.
Responde ÚNICAMENTE en formato JSON válido, sin bloques de código markdown:
{{"sentimiento": "positivo|negativo|neutro", "razon": "justificación breve"}}

Texto: {text}"""
    
    response = llm.invoke(prompt)
    texto_limpio = extraer_texto(response).strip()
    
    # Limpiamos por si el modelo envuelve el JSON en ```json ... ```
    texto_limpio = re.sub(r"^```json\s*|\s*```$", "", texto_limpio, flags=re.MULTILINE).strip()
    
    try:
        return json.loads(texto_limpio)
    except json.JSONDecodeError:
        return {"sentimiento": "neutro", "razon": "Error en análisis"}

# 5. Función de Combinación
def merge_results(data):
    """Combina los resultados de ambas ramas en un formato unificado"""
    return {
        "resumen": data["resumen"],
        "sentimiento": data["sentimiento_data"]["sentimiento"],
        "razon": data["sentimiento_data"]["razon"]
    }

# 6. Función de Procesamiento Principal
def process_one(t):
    resumen = generate_summary(t)              # Llamada 1 al LLM
    sentimiento_data = analyze_sentiment(t)    # Llamada 2 al LLM
    return merge_results({
        "resumen": resumen,
        "sentimiento_data": sentimiento_data
    })

process = RunnableLambda(process_one)

# 7. Construcción de la Cadena Final
chain = preprocessor | process

# 8. Probando tu Sistema
if __name__ == "__main__":
    textos_prueba = [
        "¡Me encanta este producto! Funciona perfectamente y llegó muy rápido.",
        "El servicio al cliente fue terrible, nadie me ayudó con mi problema.",
        "El clima está nublado hoy, probablemente llueva más tarde."
    ]
    
    for texto in textos_prueba:
        resultado = chain.invoke(texto)
        print(f"Texto: {texto}")
        print(f"Resultado: {resultado}")
        print("-" * 50)

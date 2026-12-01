from langchain_google_genai import ChatGoogleGenerativeAI
from models.cv_model import AnalisisCV
from prompts.cv_prompts import crear_sistema_prompts

def crear_evaluador_cv():
    modelo_base = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        thinking_level="minimal"
    )

    modelo_estructurado = modelo_base.with_structured_output(AnalisisCV) # con base al modelo que ya habriamos creado
    chat_prompt = crear_sistema_prompts() # promps creados anteriormente
    cadena_evaluacion = chat_prompt | modelo_estructurado 

    return cadena_evaluacion

def evaluar_candidato(texto_cv: str, descripcion_puesto: str) -> AnalisisCV: # con la notacion -> indicamos que queremos que nos regrese en este caso es el modelo AnalisisCV
    try:
        cadena_evaluacion = crear_evaluador_cv()

        resultado = cadena_evaluacion.invoke({
            "texto_cv": texto_cv,
            "descripcion_puesto": descripcion_puesto
        })

        return resultado
    
    except Exception as e: # En la exception regresamos un objeto del mismo tipo pero inicalizado con datos para no romper el proyecto.
        return AnalisisCV(
            nombre_candidato="Error en procesamiento.",
            experiencia_años=0,
            habilidades_clave=["Error al procesar CV"],
            education="No se puede determinar.",
            experiencia_relevante="Error durante el análisis.",
            fotalezas=["Requiere revisión manual del CV"],
            areas_mejora=["Verificar formato y legibilidad del PDF"],
            porcetaje_ajuste=0
        )

import json
import os
import time
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import PromptTemplate

ARCHIVO_HISTORIAL = "historial.json"

# Funciones para guardar y cargar el historial en disco
def cargar_historial():
    if os.path.exists(ARCHIVO_HISTORIAL):
        with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as f:
            datos = json.load(f)
            mensajes = []
            for item in datos:
                if item["role"] == "user":
                    mensajes.append(HumanMessage(content=item["content"]))
                elif item["role"] == "assistant":
                    mensajes.append(AIMessage(content=item["content"]))
            return mensajes
    return []

def guardar_historial(mensajes):
    datos = []
    for msg in mensajes:
        if isinstance(msg, HumanMessage):
            datos.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            datos.append({"role": "assistant", "content": msg.content})
    with open(ARCHIVO_HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

# 1. Configurar página
st.set_page_config(page_title="Chatbot básico", page_icon="🤖")
st.title("🤖 Chatbot básico con LangChain")
st.markdown("Este es un *chatbot de ejemplo* construido con LangChain + Streamlit.")

# 2. Barra lateral: Configuración y Botón de Nueva Conversación
with st.sidebar:
    st.header("Configuración")
    model_name = st.selectbox(
        "Modelo (Gratis)",
        ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    )
    
    opciones_nivel = ["minimal", "low", "medium", "high"] if "lite" in model_name else ["low", "medium", "high"]
    thinking_level = st.select_slider(
        "Nivel de razonamiento",
        options=opciones_nivel,
        value="minimal" if "lite" in model_name else "low"
    )
    
    st.divider()
    
    # Botón de Nueva Conversación (limpia memoria y borra el archivo)
    if st.button("🗑️ Nueva conversación", use_container_width=True):
        st.session_state.mensajes = []
        if os.path.exists(ARCHIVO_HISTORIAL):
            os.remove(ARCHIVO_HISTORIAL)
        st.rerun()

# 3. Inicializar el modelo
chat_model = ChatGoogleGenerativeAI(
    model=model_name,
    thinking_level=thinking_level,
    convert_system_message_to_human=True,
    max_retries=1
)

# 4. Definir el PromptTemplate
prompt_template = PromptTemplate(
    input_variables=["mensaje", "historial"],
    template="""Eres un asistente útil y amigable llamado ChatBot Pro.

Historial de conversación:
{historial}

Responde de manera clara y concisa a la siguiente pregunta: {mensaje}"""
)

# 5. Crear la cadena usando LCEL
cadena = prompt_template | chat_model

# 6. Función auxiliar para extraer texto limpio
def limpiar_texto(contenido):
    if isinstance(contenido, list):
        return "".join(
            bloque.get("text", "") for bloque in contenido if isinstance(bloque, dict)
        )
    return str(contenido)

# 7. Inicializar historial cargándolo desde el archivo JSON si existe
if "mensajes" not in st.session_state: 
    st.session_state.mensajes = cargar_historial()

# 8. Mostrar historial previo en la interfaz
for msg in st.session_state.mensajes:
    if isinstance(msg, SystemMessage):
        continue
    role = "assistant" if isinstance(msg, AIMessage) else "user"
    with st.chat_message(role):
        st.markdown(limpiar_texto(msg.content))

# 9. Generador de streaming
def generar_stream_lcel(datos_entrada):
    for chunk in cadena.stream(datos_entrada):
        texto = limpiar_texto(chunk.content)
        for palabra in texto.split(" "):
            yield palabra + " "
            time.sleep(0.02)

# 10. Entrada de usuario
pregunta = st.chat_input("Escribe tu mensaje:")

if pregunta:
    with st.chat_message("user"):
        st.markdown(pregunta)
    
    historial_texto = ""
    for msg in st.session_state.mensajes:
        quien = "Usuario" if isinstance(msg, HumanMessage) else "ChatBot Pro"
        historial_texto += f"{quien}: {limpiar_texto(msg.content)}\n"
    
    datos_entrada = {
        "mensaje": pregunta,
        "historial": historial_texto if historial_texto else "Sin mensajes previos."
    }

    with st.chat_message("assistant"):
        try:
            with st.spinner("Pensando..."):
                texto_final = st.write_stream(generar_stream_lcel(datos_entrada))
            
            # Guardamos en memoria y en el archivo JSON
            st.session_state.mensajes.append(HumanMessage(content=pregunta))
            st.session_state.mensajes.append(AIMessage(content=texto_final))
            guardar_historial(st.session_state.mensajes)
            
        except Exception as e:
            st.error(f"❌ Error al generar la respuesta: {e}")

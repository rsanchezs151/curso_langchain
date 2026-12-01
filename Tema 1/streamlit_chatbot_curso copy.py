import time
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import PromptTemplate

# 1. Configurar página
st.set_page_config(page_title="Chatbot básico", page_icon="🤖")
st.title("🤖 Chatbot básico con LangChain")
st.markdown("Este es un *chatbot de ejemplo* construido con LangChain + Streamlit.")

# 2. Barra lateral
with st.sidebar:
    st.header("Configuración")
    model_name = st.selectbox(
        "Modelo (Gratis)",
        ["gemini-3.5-flash-lite", "gemini-3.8-flash"],
    )
    
    opciones_nivel = ["minimal", "low", "medium", "high"] if "lite" in model_name else ["low", "medium", "high"]
    thinking_level = st.select_slider(
        "Nivel de razonamiento",
        options=opciones_nivel,
        value="minimal" if "lite" in model_name else "low"
    )

# 3. Inicializar el modelo
chat_model = ChatGoogleGenerativeAI(
    model=model_name,
    thinking_level=thinking_level,
    convert_system_message_to_human=True
)

# 4. Definir el PromptTemplate del ejercicio
prompt_template = PromptTemplate(
    input_variables=["mensaje", "historial"],
    template="""Eres un asistente útil y amigable llamado ChatBot Pro.

Historial de conversación:
{historial}

Responde de manera clara y concisa a la siguiente pregunta: {mensaje}"""
)

# 5. Función para limpiar formato de mensajes
def limpiar_texto(contenido):
    if isinstance(contenido, list):
        return "".join(
            bloque.get("text", "") for bloque in contenido if isinstance(bloque, dict)
        )
    return str(contenido)

# 6. Inicializar historial
if "mensajes" not in st.session_state: 
    st.session_state.mensajes = []

# 7. Mostrar historial previo en la interfaz
for msg in st.session_state.mensajes:
    if isinstance(msg, SystemMessage):
        continue
    role = "assistant" if isinstance(msg, AIMessage) else "user"
    with st.chat_message(role):
        st.markdown(limpiar_texto(msg.content))

# 8. Generador de streaming fluido
def generar_stream(prompt_formateado):
    for chunk in chat_model.stream(prompt_formateado):
        texto = ""
        if isinstance(chunk.content, list):
            for bloque in chunk.content:
                if isinstance(bloque, dict) and "text" in bloque:
                    texto += bloque["text"]
        elif isinstance(chunk.content, str):
            texto = chunk.content
            
        for palabra in texto.split(" "):
            yield palabra + " "
            time.sleep(0.02)

# 9. Entrada de usuario
pregunta = st.chat_input("Escribe tu mensaje:")

if pregunta:
    # Mostrar pregunta actual
    with st.chat_message("user"):
        st.markdown(pregunta)
    
    # Convertir el historial guardado en texto plano para la variable {historial}
    historial_texto = ""
    for msg in st.session_state.mensajes:
        quien = "Usuario" if isinstance(msg, HumanMessage) else "ChatBot Pro"
        historial_texto += f"{quien}: {limpiar_texto(msg.content)}\n"
    
    # Rellenar el PromptTemplate con el historial y la pregunta nueva
    prompt_final = prompt_template.format(
        mensaje=pregunta,
        historial=historial_texto if historial_texto else "Sin mensajes previos."
    )
    
    # Guardar la pregunta del usuario en memoria
    st.session_state.mensajes.append(HumanMessage(content=pregunta))

    # Generar respuesta usando el prompt estructurado
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            texto_final = st.write_stream(generar_stream(prompt_final))
            
    st.session_state.mensajes.append(AIMessage(content=texto_final))

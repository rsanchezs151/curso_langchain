from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

# Usamos el modelo exacto que te pide la API de Google
chat = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    convert_system_message_to_human=True
)

# Mantén tu plantilla limpia con las comillas triples
plantilla = PromptTemplate(
    input_variables=["nombre"],
    template="""Saluda al usuario con su nombre.
Nombre del usuario: {nombre}
Asistente:"""
)

# Estructura moderna LCEL
chain = plantilla | chat

# Invocación pasando el diccionario de datos
resultado = chain.invoke({"nombre": "Carlos"})

# Imprime el contenido limpio en consola
print(resultado.content)

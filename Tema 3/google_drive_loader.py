from langchain_community.document_loaders import GoogleDriveLoader

credentials_path = "C:\\Users\\bebet\\curso_langchain\\Tema 3\\credenctials.json"
token_path = "C:\\Users\\bebet\\curso_langchain\\Tema 3\\token.json"

loader = GoogleDriveLoader(
    folder_id="1-eLQjcE8gFUw1ln8tcemkkvRM9o8SAf7",
    credentials_path=credentials_path,
    token_path=token_path,
    recursive=True
)

documents = loader.load()

print(f"Metadatos: {documents[0].metadata}")
print(f"Contenido: {documents[0].page_content}")
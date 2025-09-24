import chromadb

client = chromadb.PersistentClient(path="./chroma_db")
print("Chroma client ready!")

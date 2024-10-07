# Initialize Pinecone client
import os
# pincecone client
import pinecone
# Langchain wrapper for pinecone client
from langchain.vectorstores.pinecone import Pinecone
# Imbeddings we are using
from app.chat.embeddings.openai import embeddings


# Initialize `pinecone client`
pinecone.Pinecone(
  api_key=os.getenv('PINECONE_API_KEY'),
  environment=os.getenv('PINECONE_ENV_NAME')
)

# `LangChain Wrapper` to wrap up the pinecone client
# We already have `pinecone index` (docs) in Pinecone server (We do not need to create it again)
# It is created pinecone server when we setup in that website.

# **** So now it wraps up Pinecone Vector DB and Embeddings object created in embeddings
vector_store = Pinecone.from_existing_index(
  # pinecone index (docs)
  os.getenv('PINECONE_INDEX_NAME'),
  # imbeddings
  embeddings,
)
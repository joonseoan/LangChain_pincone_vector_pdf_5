# Initialize Pinecone client
import os
import pinecone
from langchain.vectorstores.pinecone import Pinecone
from app.chat.embeddings.openai import embeddings


# Initialize Pinecone client
pinecone.Pinecone(
  api_key=os.getenv('PINECONE_API_KEY'),
  environment=os.getenv('PINECONE_ENV_NAME')
)

# LangChain Wrapper to wrap up the pinecone client
# We already have pinecone index in Pinecone server (We do not need to create it again)
# So now it wraps up Pinecone Vector DB and Embeddings object created in embeddings
vector_store = Pinecone.from_existing_index(
  os.getenv('PINECONE_INDEX_NAME'),
  embeddings,
)
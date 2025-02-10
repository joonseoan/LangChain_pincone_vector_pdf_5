# Initialize Pinecone client
import os
# pincecone client
import pinecone
# Langchain wrapper for pinecone client
from langchain.vectorstores.pinecone import Pinecone
# Embeddings we are using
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
  # embeddings
  embeddings,
)


"""
In LangChain, a retriever is a component that fetches relevant information or documents in response to a query. 
The retriever's role is to connect the user's question or input with relevant data from 
such as databases, vector stores, or document, collections.

This makes it essential for various tasks in applications like chatbots, search engines, and question-answering systems, 
where retrieving the right information quickly is crucial.

Here’s how it typically works:

Input Parsing: The retriever takes a user query (e.g., a question or keyword).

Similarity Search: It then performs a search, often using embeddings (vector representations of text), 
to find the most relevant information. This search can be performed against a knowledge base, vector database 
(like Pinecone, Weaviate, etc.), or a document store.

Return Relevant Information: The retriever returns the top matches, which can then be fed into a model or a prompt 
to generate a response or provide direct information to the user.

In LangChain, you can configure different retriever types based on your use case. For example:
1) Similarity-based Retrievers: Use embeddings to find contextually relevant documents.

2) Keyword-based Retrievers: Use keywords to retrieve specific matches, which can be helpful for structured data.

3) Hybrid Retrievers: Combine keyword and similarity-based approaches for broader, more flexible searches.
"""

# By using "pdf_id" we can scope the retriever to find the right answer from the user input.
def build_retriever(chat_args, k):
  search_kwargs = {
    "filter": { "pdf_id": chat_args.pdf_id },
    # "k" specifies how many documents we want to have returned by any similarity search.
    # In LangChain, similarity search is commonly used to retrieve documents that are most similar to a given user query. 
    # By default k is 1 which means give us back one document
    "k": k,
  }
  
  return vector_store.as_retriever(
    search_kwargs=search_kwargs,
  )
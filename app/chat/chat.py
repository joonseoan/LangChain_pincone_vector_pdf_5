from app.chat.models import ChatArgs
from app.chat.vector_stores.pinecone import build_retriever

# chat_args: who are trying to generate some text for.
# it includes conversation_id, pdf_id, metadata, and streaming flag.

# `build_chat` will build a retriever for us.
# chat_args is implemented to customize the retriever in some way
def build_chat(chat_args: ChatArgs):
    # Now we got retriever from pincone.
    retriever =  build_retriever(chat_args)
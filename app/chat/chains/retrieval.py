from langchain.chains import ConversationalRetrievalChain
from app.chat.chains.steamable import StreamableChain
from app.chat.chains.traceable import TraceableChain


# [IMPORTANT]
# Using Mixin
class StreamingConversationalRetrievalChain(
  TraceableChain, StreamableChain, ConversationalRetrievalChain
):
  pass

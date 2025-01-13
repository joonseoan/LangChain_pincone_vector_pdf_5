from langchain.chains import ConversationalRetrievalChain
from app.chat.chains.steamable import StreamableChain


# [IMPORTANT]
# Using Mixin
class StreamingConversationalRetrievalChain(StreamableChain, ConversationalRetrievalChain):
  pass

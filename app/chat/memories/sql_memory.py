# https://docs.pydantic.dev/latest
# from pydantic import BaseModel
from langchain.memory import ConversationBufferMemory
# from langchain.schema import BaseChatMessageHistory

# from app.web.api import (
#   get_messages_by_conversation_id,
#   add_message_to_conversation,
# )

from app.chat.memories.histories.sql_history import SqlMessageHistory

# Since we use `sql_history.py`
# # extends to `BaseChatMessageHistory`
# class SqlMessageHistory(BaseChatMessageHistory, BaseModel):
#   # `conversation_id` is from `new_chat` that is memorized `history`
#   # [IMPORTANT]
#   # Without constructor, the value should be assigned in instantiation
#   conversation_id: str

#   @property
#   def messages(self):
#     return get_messages_by_conversation_id(conversation_id=self.conversation_id)


#   def add_message(self, message):
#     return add_message_to_conversation(
#       # conversation_id
#       conversation_id=self.conversation_id,
#       # human / ai
#       role=message.type,
#       # message
#       content=message.content,
#     )
  

#   # will not use this
#   def clear(self):
#     pass


def build_memory(chat_args):
  return ConversationBufferMemory(
    # instead of `ChatMessageHistory`
    chat_memory=SqlMessageHistory(conversation_id=chat_args.conversation_id),
    # it gives us all of the previous conversations in the form of an actual message object as supposed to a big string
    return_messages=True,
    memory_key="chat_history",
    output_key="answer",
  )


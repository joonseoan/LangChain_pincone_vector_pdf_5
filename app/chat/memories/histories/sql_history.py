from pydantic import BaseModel
from langchain.schema import BaseChatMessageHistory

from app.web.api import (
  get_messages_by_conversation_id,
  add_message_to_conversation,
)

# extends to `BaseChatMessageHistory`
class SqlMessageHistory(BaseChatMessageHistory, BaseModel):
  # `conversation_id` is from `new_chat` that is memorized `history`
  # [IMPORTANT]
  # Without constructor, the value should be assigned in instantiation
  conversation_id: str

  @property
  def messages(self):
    return get_messages_by_conversation_id(conversation_id=self.conversation_id)


  def add_message(self, message):
    return add_message_to_conversation(
      # conversation_id
      conversation_id=self.conversation_id,
      # human / ai
      role=message.type,
      # message
      content=message.content,
    )
  

  # will not use this
  def clear(self):
    pass

from langchain.chat_models import ChatOpenAI
from app.chat.models import ChatArgs


def build_llm(chat_args: ChatArgs):
  # Making ChatOpenAI has streaming flag.
  return ChatOpenAI(streaming=chat_args.streaming)
  
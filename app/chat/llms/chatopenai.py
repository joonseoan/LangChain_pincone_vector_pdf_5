from langchain.chat_models import ChatOpenAI
from app.chat.models import ChatArgs


def build_llm(chat_args: ChatArgs):
  print('build_llm ==========================================>>>>>>', chat_args)
  # Making ChatOpenAI has streaming flag from the web UI.
  # We define ChatArgs in model in `app.chat`
  return ChatOpenAI(streaming=chat_args.streaming)
  
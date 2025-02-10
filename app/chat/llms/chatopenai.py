from langchain.chat_models import ChatOpenAI
from app.chat.models import ChatArgs


def build_llm(chat_args: ChatArgs, llm_model_name):
  print('build_llm ==========================================>>>>>>', chat_args)
  # Making ChatOpenAI has streaming flag from the web UI.
  # We define ChatArgs in model in `app.chat`
  return ChatOpenAI(
    streaming=chat_args.streaming,
    # 2) instead of hard coding
    model_name=llm_model_name

    # 1)
    # define the name of model that we want to use
    # OpenAI provides many different models to us
    # model_name="gpt-3.5-turbo" # It is default. This is what we get if do not specify a model name at all
  )
  
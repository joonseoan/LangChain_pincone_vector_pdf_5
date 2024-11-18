"""
This file is only for temp testing for `streaming`
"""

from typing import Any
from uuid import UUID
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain.callbacks.base import BaseCallbackHandler
from dotenv import load_dotenv
from langchain_core.outputs import ChatGenerationChunk, GenerationChunk

load_dotenv()


# To avoid `LLMChain` does not receive chunk from `ChatOpenAI`.
# It should be used in `ChatOpenAI`
class StreamingHandler(BaseCallbackHandler):
  def on_llm_new_token(self, token: str, **kwargs):
    print(token)


# Should streaming true.
# `string=True` controls how OpenAI responds
# which means that it forces OpenAI to stream to LangChain.
# It does not impact on the out result btw because it only works from OpenAI to LangChain.
# The client still see the no chunk as long as we use `chat(messages)` below.
chat = ChatOpenAI(
  streaming=True,
  callbacks=[StreamingHandler()]
)

# without importing many codes here (It is a short-cut way)
prompt = ChatPromptTemplate.from_messages([
  # "human": type of message
  # "content": actual message template
  ("human", "{content}")
])

# 1) Without Chains
# `prompt` turns into a `list of messages` that I could feed into my chat model
# messages = prompt.format_messages(content="tell me a joke")

# show us message with a template, `ChatPromptTemplate`
# print(messages)

# [IMPORTANT]
# Unlike other language, we can call an instance as through it were a function.
# There are different ways to call instance.

# 2) chat.stream
# `stream` forces streaming everywhere regardless of the `streaming` flag above
# even it has `OpenAI(streaming=False)` because `stream` overrides `OpenAI(streaming=True)`.

# Output will be "generator": `<generator object BaseChatModel.stream at 0x785763e03b60>`
# "generator" is like a for loop that allows us to receive little chunks of information.
# output= chat.stream(messages)

# for chunk_message in output:
#   print(chunk_message)


# 1) By default `__call__`
# Python is gonna run a magic method called `__call__` by default.
# `__call__` controls how OpenAI responds to LangChain and also controls how LangChain
# responds to us (our code). So in this case, "controls how OpenAI responds to LangChain" is
# overlapped with `chat = ChatOpenAI(streaming=True)` above. In other words, the response is going to be streamed
# over the segment.

# output = chat(messages)  # it is 100% same as chat.__call__(messages)


# 2) By using Chain

# Chain do not want to stream
# Response do not have chunk in this case.
# When we use `LLMChain`, `ChatOpenAI` above works with OpenAI servers (chunk by chunk)
# However `LLMChain` does not work with `ChatOpenAI` with chunk by chunk.
# `LLMChain` always processes with full response, not with chunk.
# chain = LLMChain(llm=chat, prompt=prompt)
# output = chain("Tell me a joke")

# even with `steam`, it does not work chunk by chunk. It still works in a synchronous way.
# output = chain.stream(input={"content": "tell me a joke"})

# for output_message in output:
#   print(output_message)

# print(output)


# 3) By using Chain with Callback
# So to avoid this issue from `LLMChain`, we will use a callback function, `StreamingHandler`
# which implements the `on_llm_new_token` method in `ChatOpenAI`. (Please fin the code above).
# Once again it should be used in `ChatOpenAI`

chain = LLMChain(llm=chat, prompt=prompt)
# output = chain("Tell me a joke")

# even with `steam`, it does not work chunk by chunk. It still works in a synchronous way.
output = chain.stream(input={"content": "tell me a joke"})

for output_message in output:
  print(output_message)

print(output)

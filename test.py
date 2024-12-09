"""
This file is only for temp testing for `streaming`
"""

from typing import Any, Dict, Iterator
from uuid import UUID
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain.callbacks.base import BaseCallbackHandler
from dotenv import load_dotenv

from langchain_core.outputs import ChatGenerationChunk, GenerationChunk, LLMResult
from langchain_core.runnables.config import RunnableConfig

# Python has Queue logic by itself
from queue import Queue
# Concurrency
from threading import Thread

load_dotenv()

# 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
# queue = Queue()

# To avoid `LLMChain` does not receive chunk from `ChatOpenAI`.
# There should be overloads of the methods to be used in `ChatOpenAI` server
class StreamingHandler(BaseCallbackHandler):
  def __init__(self, queue: Queue):
    self.queue = queue

  # [Receive token = chunk from `ChatOpenAI`]
  # Receive streaming chunk by invoke callback call in `ChatOpenAI`
  def on_llm_new_token(self, token: str, **kwargs):
    # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
    self.queue.put(token)

    # 1)
    # we have response `token` from OpenAI server
    # and each token's str should be placed in queue
    # print(token)
    # Please remember that queue is first in first out
    # queue.put(token)  # add the first, second, third index .....

  # [End of response]
  # OpenAI server will call this `on_llm_end` method when it finishes the response.
  # We generate the indication / signal when we need to finish the response from the OpenAI server
  # We will put `None` in the response as an end signal. We can put any other thing like special string
  # instead of `None`.
  def on_llm_end(self, response, **kwargs):
    # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
    self.queue.put(None)

    # 1)
    # queue.put(None)

  # [End of response in Error]
  # When there is an error in OpenAI
  def on_llm_error(self, error, **kwargs):
    # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
    self.queue.put(None)

    #1)
    # queue.put(None)
    

# Should streaming true.
# `string=True` controls how OpenAI responds with `streaming` chunk to the chain.
# It does not impact on the result btw because it only works from OpenAI to LangChain (in response).
# The client still see the no chunk as long as we use `chat(messages)` below.
chat = ChatOpenAI(
  streaming=True,
  # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
  # callbacks=[StreamingHandler()]
)


# without importing many codes here (It is a short-cut way)
prompt = ChatPromptTemplate.from_messages([
  # "human": type of message
  # "content": actual message template
  ("human", "{content}")
])

# 1) Without Chains
# `prompt` turns into a `list of messages` that I could feed into my chat model
messages = prompt.format_messages(content="tell me a joke")

# show us message with a template, `ChatPromptTemplate`
print(messages)  # [HumanMessage(content='tell me a joke')]


# [IMPORTANT]
# Unlike other language, we can call an instance as through it were a function.
# There are different ways to call instance.

# 2) chat.stream
# `stream` forces streaming everywhere regardless of the `streaming` flag above
# even it has `OpenAI(streaming=False)` because `stream` overrides `OpenAI(streaming=True)`.

# Output will be "generator": `<generator object BaseChatModel.stream at 0x785763e03b60>`
# "generator" is like a for loop that allows us to receive little chunks of information.
# output = chat.stream(messages)

# for chunk_message in output:
#   # chunk_message.content format
#   """
#   content='Why'
#   Why
#   content=' couldn'
#   couldn
#   content="'t"
#   't
#   content=' the'
#   the
#   content=' bicycle'
#   bicycle
#   content=' stand'
#   stand
#   """
#   print(chunk_message)

# `<generator>`
# print(output)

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

# even with `stream`, it does not work chunk by chunk. It still works in a synchronous way.
# output = chain.stream(input={"content": "tell me a joke"})

# for output_message in output:
#   print(output_message)

# print(output)


# 3) By using Chain with Callback (Asynchronous way)
# So to avoid this issue from `LLMChain`, we will use a callback function, `StreamingHandler`
# which implements the `on_llm_new_token` method in `ChatOpenAI`. (Please find the code above).
# Once again it should be used in `ChatOpenAI`

# chain = LLMChain(llm=chat, prompt=prompt)
# output = chain("Tell me a joke")

# even with `steam`, it does not work chunk by chunk. It still works in a synchronous way.
# However, if we use callback with `StreamingHandler`, we can see it works in chunk by chunk.

# output = chain.stream(input={"content": "tell me a joke"})

# for output_message in output:
#   print(type(output_message))

# print(output)


# It still works in the same way
"""
# chain = LLMChain(llm=chat, prompt=prompt)
# output = chain("Tell me a joke")
"""
# output = chain('Tell me about a joke')
# print(output)


# Now we need to change the format from Chain. It should use a format <generator> like the one without Chain.
# which means that the current output is still object, not a string like the one `<generator>`. (We can get string in generator)
# Hence, we need to get the way of string


# 4) Get string format
# Run LLMChain to interact with `StreamingHandler` that receives the response from OpenAI


# step 1) Make a subclass from `LLMChain` and override `stream` method
# class StreamingChain(LLMChain):
#   def stream(self, input):
#     print('Hi there')


# chain = StreamingChain(llm=chat, prompt=prompt)
# chain.stream('afasfasdf')


# step 2) `stream` method to return `<generator>` like the one without Chain
# By using `yield` keyword, we can get `<generator>`.
# class StreamingChain(LLMChain):
#   def stream(self, input):
#     yield 'Hi'
#     yield 'there'
    

# chain = StreamingChain(llm=chat, prompt=prompt)


# for output in chain.stream('afadsf'):
#   # hi
#   # there
#   print(output)


# step 3) `stream` method should run chain
# class StreamingChain(LLMChain):
#   def stream(self, input):
#     # self is the reference of this class. It is special thing that is same as "we can call instance" above.
#     # Therefore it is like `self.__call__(input)`
#     # It is to run LLM `chain` by itself in this class
#     # because we created this subclass but it does not directly call `LLMChain`
#     message = self(input)
#     print(message) # {'content': 'tell me a joke', 'text': "Why don't scientists trust atoms?\n\nBecause they make up everything!"}
#     yield 'Hi'
#     yield 'there'
    

# chain = StreamingChain(llm=chat, prompt=prompt)


# for output in chain.stream(input={"content": "tell me a joke"}):
#   pass
#   print(output)


# # step 4) Get a token from `StreamingHandler`'s `on_llm_new_token` that uses `Queue`
# class StreamingChain(LLMChain):
#   def stream(self, input):
#     # [IMPORTANT]
#     # We need to run chain itself
#     # However, this chain (still LLMChain) still wants to the assembled full response
#     # even though `StreamingHandler`'s each token is received chunk by chunk in `queue`.
#     # which means the `while` loop will not be executed until `self(input)` recognize it have the assembled full response
#     # that is sent over the LLMChain. (Solution is we need to run multiple thread!)
#     self(input)
#     while True:
#       token = queue.get()
#       # print("token", token)
#       yield token
    

# chain = StreamingChain(llm=chat, prompt=prompt)


# for output in chain.stream(input={"content": "tell me a joke"}):
#   pass
#   print(output)


# step 5) Threading LLMChain to avoid waiting for the full response
# class StreamingChain(LLMChain):
#   def stream(self, input):
#     # step 7) Isolating LLMChain to each user
#     # To isolate `Queue` and `StreamingHandler` for each user, we need to create the new instance for each user.
#     # Otherwise, `Queue` and `StreamingHandler` will be shared to all the user.
#     queue = Queue()
#     # StreamingHandler will be initialize with `queue`, an instance variable.
#     handler = StreamingHandler(queue)

#     # For threading, we need to use separate function
#     # To run `LLMChain` (Language model)
#     def task():
#       # Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
#       # we need to implement callback here instead of the one `ChatOpenAI`.
#       # SteamingChain's task function can implement callback for `ChatOpenAI`
#       self(input, callbacks=[handler])
    
#     # When I review, need to review Python Thread!!!! ------------------> IMPORTANT
#     # It is kind of I am starting a function and then I will do different work.??????????

#     # As soon as it start, almost separate program is gonna start up.
#     # It is gonna execute that `def task()` alone. It is lower priority. And then meanwhile,
#     # in our main program, we are going to move onto the while loop below which is higher priority.
#     # Now we can see there is no delay to get the response because Thread will be interrupted in a while of `while` loop.
#     Thread(target=task).start()

#     while True:
#       token = queue.get()
#       # print("token", token)
#       # step 6) End while loop by implementing `on_llm_end` above in Streaming Handler
#       if token is None:
#         break
#       # What is yield???????????/
#       yield token


# step 8)
# Using Mixin to be used for different Chain like LLMChain, ConversationalChain, etc.
class StreamableChain(LLMChain):
  def stream(self, input):
    queue = Queue()
    handler = StreamingHandler(queue)

    def task():
      self(input, callbacks=[handler])
    
    Thread(target=task).start()

    while True:
      token = queue.get()

      if token is None:
        break

      yield token


# By using Mixin
# StreamingChain extends StreamableChain extends LLMChain
# So StreamableChain can have different parents
class StreamingChain(StreamableChain, LLMChain):
  pass


# Then we can find another class, using StreamableChain.
# class StreamingConversationalRetrievalChain(StreamableChain, ConversationalRetrievalChain):
#   pass


chain = StreamingChain(llm=chat, prompt=prompt)


for output in chain.stream(input={"content": "tell me a joke"}):
  print(output)

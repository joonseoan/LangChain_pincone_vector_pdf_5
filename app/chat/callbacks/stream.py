# For StreamingHandler to stream the responses from OpenAI -> LangChain -> Our server

from langchain.callbacks.base import BaseCallbackHandler
from queue import Queue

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

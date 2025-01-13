# For StreamingHandler to stream the responses from OpenAI -> LangChain -> Our server
from langchain.callbacks.base import BaseCallbackHandler
from queue import Queue

class StreamingHandler(BaseCallbackHandler):
  def __init__(self, queue: Queue):
    self.queue = queue
    # Since we need to implement streaming=True only for the language model with the `Combined Docs Chain`
    # `set` is going to keep track of all `run_ids` that correspond with a model that has streaming enabled.
    # We want to make sure whenever that `run_id` shows up inside of `on_llm_end`
    # we allow this event or this method puts `None` into the queue.
    # Otherwise, if that `run_id` is not inside the set, it must not be a streaming model.
    self.streaming_run_ids = set()

  # starts when `StreamingHandler` very initializes.
  # Hence we can add model `run_id` with `streaming=True` to avoid `Condense Question Chain`
  def on_chat_model_start(self, serialized, messages, run_id, **kwargs):
    # "serialized: " from the first language model with `Condense Question Chain`. `But streaming=False`
    print("serialized: ", serialized)
    # "run_id" is from the second language model with `Combined Docs Chain `. `streaming=True`
    print("run_id: ", run_id)

    # So only `serialized` has `streaming=True` should be assigned to the `streaming_runs_id`
    if serialized["kwargs"]["streaming"]:
      self.streaming_run_ids.add(run_id)
    
  

  # [Receive token = chunk from `ChatOpenAI`]
  # Receive streaming chunk by invoke callback call in `ChatOpenAI`
  def on_llm_new_token(self, token, **kwargs):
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
  def on_llm_end(self, response, run_id,  **kwargs):
    # 3) Since we need to prevent `Condense Question Chain` should not end the conversation before `Combined Docs Chain`
    # which means avoiding `Condense Question Chain`
    if run_id in self.streaming_run_ids:
      self.queue.put(None)
      # `run_id`, is not needed any more.
      self.streaming_run_ids.remove(run_id)
    

    # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
    # self.queue.put(None)

    # 1)
    # queue.put(None)

  # [End of response in Error]
  # When there is an error in OpenAI
  def on_llm_error(self, error, **kwargs):
    # 2) Since we setup `self.queue` to isolate StreamingHandler and Queue for each user
    self.queue.put(None)

    #1)
    # queue.put(None)

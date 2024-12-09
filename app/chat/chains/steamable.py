from threading import Thread
from langchain.chains import LLMChain
from app.chat.callbacks.stream import StreamingHandler
from queue import Queue
from flask import current_app


class StreamableChain(LLMChain):
  def stream(self, input):
    queue = Queue()
    handler = StreamingHandler(queue)

    def task(app_context):
      # access to context inside thread
      # Then we can access to database inside app.
      # Only for flask. If we are using different api, we do not need to access `app_context`
      app_context.push()
      self(input, callbacks=[handler])
    
    Thread(target=task, args=[current_app.app_context()]).start()

    while True:
      token = queue.get()

      if token is None:
        break

      yield token
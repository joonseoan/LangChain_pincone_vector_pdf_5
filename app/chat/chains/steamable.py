from threading import Thread
from app.chat.callbacks.stream import StreamingHandler
from queue import Queue
from flask import current_app


class StreamableChain:
  def stream(self, input):
    queue = Queue()
    handler = StreamingHandler(queue)

    def task(app_context):
      # Access to context inside thread
      # Then we can access to database inside app.
      # Only for flask. If we are using different api, we do not need to access `app_context`
      app_context.push()
      # We passed in specifically the handler to our `StreamableChain`
      # We are defining our handler and passing it into the chain at call time
      # When we call the chain, we par passing handler.
      # It is kind of hard for ust to to avoid this kind of implementation
      # because `task` is the requirement of how we have set everything up on the streaming side.
      # In this case, the `StreamingHandler` takes effect on the all elements like retriever, llm, etc.
      # Then `Condense Question Chain` will always work (We can't avoid it).

      # Now we can do to avoid this, we need to implement streaming=False and streaming=True for each LLM (ChatOpenAI)
      self(input, callbacks=[handler])
    
    # `args=[current_app.app_context()` is only for Flask lib
    Thread(target=task, args=[current_app.app_context()]).start()

    while True:
      token = queue.get()

      if token is None:
        break

      yield token
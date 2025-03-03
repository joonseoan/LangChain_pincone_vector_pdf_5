from langfuse.model import CreateTrace
from app.chat.tracing.langfuse import langfuse

class TraceableChain:
  """
  The __call__ function in Python is a special (or "magic") method that allows an instance of a class 
  to be used as if it were a function. When you define a __call__ method in a class, 
  you enable objects of that class to be called directly, just like a regular function.

  Object invocation as a function: When you create an instance of a class that defines a __call__ method,
  you can call that instance like you would a function.
  
  Flexibility: The __call__ method allows you to define custom behavior when the object is called.
  This means you can pass any arguments to it, just like a function call.

  class CallableExample:
    def __call__(self, *args, **kwargs):
        print("The object is called with arguments:", args)
        print("And keyword arguments:", kwargs)

    # Creating an instance
    obj = CallableExample() 

    # Calling the object as if it were a function
    obj(1, 2, 3, name="John", age=30)
  """
  
  # This is a function that ultimately gets executed any time we run our chain
  # regardless of how we actually run it. This is a good function
  # that we can kind of override and add in some arguments that we always want to be present with our chain
  # whenever we execute it.
  def __call__(self, *args, **kwargs):
        # Tracing
    trace = langfuse.trace(
       CreateTrace(
         # one single conversation id generates one trace.
         id=self.metadata["conversation_id"],
         #  startTime=datetime.utcnow().isoformat(),
         metadata=self.metadata, 
       ),
    )

    # [IMPORTANT]
    callbacks = kwargs.get("callbacks", [])
    callbacks.append(trace.getNewHandler())
    # [IMPORTANT]
    # intercepting callbacks.
    kwargs["callbacks"] = callbacks

    # if wanted to just continue calling the call function, like the original implementation,
    # we would return `super().__call__(*args, **kwargs)`
    return super().__call__(*args, **kwargs)
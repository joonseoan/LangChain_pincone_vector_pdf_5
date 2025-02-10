from functools import partial
# Use relative path in `__init__.py`
from .chatopenai import build_llm


# Mapping LLM to use multiple LLM
llm_map = {
  # we are going to pull out these functions, `build_llm` and then we call them.

  # When we call partial, we pass a function and some keyword arguments. It gives us back
  # a brand new function. Whenever we call this brand new function, we are going to run this original function, `build_llm`
  # with any arguments we provided to it such as `chat_args` and that original function is also going to receive
  # any keyword arguments we put it over here like "gpt-4".
  # So by using this partial function and putting the keyword argument like this,
  # it is almost like doing like `builder(chat_args, llm_model_name="gpt=-4")`
  # We are kind of loading up these keyword arguments ahead of time
  # so we do not have to specify them later

  "gpt-4": partial(build_llm, llm_model_name="gpt-4"),
  "gpt-3.5-turbo": partial(build_llm, llm_model_name="gpt-3.5-turbo"),
}

# we want to have an already configured version of our language models returned to us
# We do not really want to specify the actual language model what we want to use here
# So we need to use `partial` function which means we can partially set the argument values
# builder = llm_map["gpt-4"]

# So now we can set `chat_args` value over here,
# And then after this call we can set `llm_model_name` inside `partial` function up there.
# builder(chat_args)  # llm that uses gpt-4
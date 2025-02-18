"""
functools.partial
The partial function from the functools module in Python is used to fix (or "freeze") 
some arguments of a function, creating a new function with fewer parameters. 

This is useful when you want to create specialized versions of a function without redefining it.

Why Use partial?
Pre-filling arguments: When you frequently call a function with the same arguments,
you can create a new function with those arguments pre-filled.

def power(base, exponent):
    return base ** exponent

# Create a new function that always squares the number
square = partial(power, exponent=2)
cube = partial(power, exponent=3)

print(square(4))  # Output: 16 (4^2)
print(cube(4))    # Output: 64 (4^3)


Improving readability: Helps create more descriptive and concise functions.

Working with callbacks: Useful when passing functions as arguments, especially when the target function expects fewer arguments.

Adapting functions to APIs: Some libraries expect functions with a specific number of parameters, 
and partial can modify function signatures accordingly.

def multiply(x, y):
    return x * y

double = partial(multiply, y=2)  # Fix y=2

numbers = [1, 2, 3, 4]
doubled_numbers = list(map(double, numbers))  # Works like multiplying each number by 2
print(doubled_numbers)  # Output: [2, 4, 6, 8]
"""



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
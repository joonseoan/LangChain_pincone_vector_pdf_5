# To avoid `Condense Question Chain`
from langchain.chat_models import ChatOpenAI
# After step 1), 2), 3)
from langchain.chains import ConversationalRetrievalChain
from app.chat.models import ChatArgs
from app.chat.chains.retrieval import StreamingConversationalRetrievalChain
from datetime import datetime

# [build]
# Since we use map instead of build_retriever directly
# from app.chat.vector_stores.pinecone import build_retriever
from app.chat.vector_stores import retriever_map


# After step 1), 2), 3)
# Since we use map instead of build_retriever directly
# from app.chat.llms.chatopenai import build_llm
from app.chat.llms import llm_map

# Since we use map instead of build_retriever directly
# from app.chat.memories.sql_memory import build_memory
from app.chat.memories import memory_map

from app.web.api import (
    set_conversation_components,
    get_conversation_components,    
)

from app.chat.score import random_component_by_score


# For tracing
# from app.chat.tracing.langfuse import langfuse
# from langfuse.model import CreateTrace


# print('CreateTrace.__annotations__ ----------> ', CreateTrace.__annotations__)
# print(dir(CreateTrace)) 
# print(CreateTrace.__fields__)


def select_component(
    component_type, component_map, chat_args,
):
  components = get_conversation_components(
     chat_args.conversation_id,
  )

  previous_component = components[component_type]

  if previous_component:
    builder = component_map[previous_component]
    # [IMPORTANT]
    # We can return multiple return values  
    return previous_component, builder(chat_args)
  else:
    # list is like `Object`. So it can make the keys in Dict to list
    # random_name = random.choice(list(component_map.keys()))
    random_name = random_component_by_score(component_type, component_map)
    builder = component_map[random_name]
    # [IMPORTANT]
    # We can return multiple return values  
    return random_name, builder(chat_args)


# `chat_args`: who are trying to generate some text for.
# it includes configuration options to customize how exactly we can generate tests
# It is provided in our web side of our applications
# For instance, `conversation_id`, `pdf_id`, `metadata`, and `streaming flag`.

# 1) Scope the "Retriever"
# `build_chat` will build a retriever for us.
# `chat_args` is implemented to customize the retriever in some way.
# In our case, by using "pdf_id", we can scope the retriever.
def build_chat(chat_args: ChatArgs):
    # 2) Generalize for build_retriever, build_llm, and build_memory
    # [IMPORTANT]
    # We can get two returns at the same time.
    retriever_name, retriever = select_component(
       "retriever",
       retriever_map,
       chat_args,
    ) 

    llm_name, llm = select_component(
       "llm",
       llm_map,
       chat_args,
    )

    memory_name, memory = select_component(
       "memory",
       memory_map,
       chat_args,
    )

    # Since we use map instead of build directly
    # memory = build_memory(chat_args)

    set_conversation_components(
       conversation_id=chat_args.conversation_id,
       llm=llm_name,
       retriever=retriever_name,
       memory=memory_name
    )

    # So it can be different in terms of each question.
    print("utils name: ", f"{retriever_name},", f"{llm_name},", f"{memory_name}")

    # Now we got retriever from pincone with "pdf_id".
    # Since we use map instead of build directly
    # retriever =  build_retriever(chat_args)

    # After step 1), 2), 3)
    # First LLM with `streaming=True` to use `Combined Docs Chain` only
    # Since we use map instead of build directly
    # llm = build_llm(chat_args)

    # Second LLM with `streaming=False`, not to use `Condense Question Chain`
    # Streaming false to avoid `Condense Question Chain`
    condense_question_llm = ChatOpenAI(streaming=False)


   #  # Tracing
   #  trace = langfuse.trace(
   #     CreateTrace(
   #       # one single conversation id generates one trace.
   #       id=chat_args.conversation_id,
   #       #  startTime=datetime.utcnow().isoformat(),
   #       metadata=chat_args.metadata, 
   #     ),
   #  )


    # Next week!!!!!!!!!!!!!!!!!!!!!1
    # What is retriever, what is chain? where they are working, app? langchain? or LLM?
    # What is prompt? What is streamable chain, what is handler in LangChain, what is StreamingHandler?
    # Review `Streaming` section again with `test.py`.

    # 2) With using streaming
    # `ConversationalRetriever` works differently depending on whether or not
    # this is the first message of the conversation. In the first message of the conversation,
    # we skip over the `Condense Question Chain`. We only implements `Combine Docs Chain`
    # 
    # `Condense Question Chain` is the part of the chain that takes the user's question
    # to the chat history (memory) if the the chat history exists.
    # 
    # This `Condense Question Chain` is only used after the very first message of the conversation.
    # So as soon as `Condense Question Chain` gets involved in the process, we can have the unexpected result.
    # The trouble is the `Condense Question Chain` and `Combine Docs Chain` are same LLM and `StreamingHandler`
    # we defined. In the `StreamingHandler` given to the OpenAI for the `callback`, as soon as the it gives us the answer,
    # LLM executes `def on_llm_end(self, response, **kwargs): and then put `None` instead of token. Then it understands that
    # the conversation is over.

    # More specifically,
    # We passed in the SteamingHandler to our `StreamableChain`
    # We are defining our handler and passing it into the chain at call time
    # When we call the chain, we are passing handler.
    # It is kind of hard for ust to to avoid this kind of implementation
    # because `task` is the requirement of how we have set everything up on the streaming side.
    # In this case, the `StreamingHandler` takes effect on the all elements like retriever, llm, etc.
    # Then `Condense Question Chain` will always work (We can't avoid it).

    # So the solution is how we tell `StreamingHandler`, `LLM` or `Chain`, we do not want to listen the `Condense Question Chain`
    # We want to only implements `Combined Docs Chain`.
    # In our scenario, we will going to use additional LLM detached from `streamingHandler` which means `streaming=False`
    # and then if the model with `streaming=False` comes in `def on_llm_end`, we will not put `None` value in the `Queue` in the `StreamingHandler`.
    return StreamingConversationalRetrievalChain.from_llm(
        # When we use `llm`, it uses `Combine Docs Chain`. In this case, we can use `StreamingHandler`
        llm=llm,
        # When we use `condense_question_llm: Optional[BaseLanguageModel] = None`, it uses `Condense Question Chain`,
        #   In this case, we should not use streamingHandler to avoid `Condense Question Chain`
        # Then we can set a new callback in `StreamingHandler`
        condense_question_llm=condense_question_llm,
        memory=memory,
        retriever=retriever,
        # uses callback to to be triggered inside `StreamingConversationalRetrievalChain`
        # back to ui and ask the question again.
      #   callbacks=[trace.getNewHandler()],
        metadata=chat_args.metadata,
    )

    # 1) Without streaming
    # we are going use class method `from_llm`
    # but it is not using `streaming`.

    # return ConversationalRetrievalChain.from_llm(
    #     llm=llm,
    #     memory=memory,
    #     retriever=retriever,
    # )


# 2) Organize and persist messages + conversations
# so they can be used by both web and chat
# Please find "memories" folder in `chat`

"""
    Previously,
    
    User Input
    (What country produces the most spice?)

    Provides "Input variables"

    Prompt

    LLM

    Output variables ---> (ConversationBufferMemory or ConversationSummaryMemory) ---> To "Input variables" from the user 

    Output

    ConversationBufferMemory: pretty much stores all of our different messages in a plain list.
    ConversationSummaryMemory: take a bunch of messages at once, kinda summarizing together and then output that summary.

    Whenever we make a use of memory, it is executed or it gets the opportunity to run at two points in time. The first
    opportunity is when the chain first is executed. In this time, memory gets the opportunity to modify these 
    "Input variables". The second opportunity is after the chain runs. And we get some output from out language model.
    The "Output variables" are also taken and fed into memory. The memory again, gets an opportunity to its own internal data.
    It can also technically modify output variables as well.

    FYI, memories themselves were not actually responsible for persisting messages. They are actually storing them into 
    History file / database by using `chat_memory` argument to persist memory.

    In our case,
    "ConversationBufferMemory" will have `chat_memory` as well. and we also need to use `ChatMessageHistory`.
    This class could be responsible for actually persisting + retrieving messages. However, to persis in SQLite,
    we will customize `ChatMessageHistory` to `SqlMessageHistory`
"""


# 3) Need to handle vague user messages -> Make a conversational Retrieval Chain
# Please find "llms" folder.

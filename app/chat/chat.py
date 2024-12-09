# After step 1), 2), 3)
from langchain.chains import ConversationalRetrievalChain
from app.chat.models import ChatArgs
from app.chat.chains.retrieval import StreamingConversationalRetrievalChain

# [build]
from app.chat.vector_stores.pinecone import build_retriever
# After step 1), 2), 3)
from app.chat.llms.chatopenai import build_llm
from app.chat.memories.sql_memory import build_memory


# `chat_args`: who are trying to generate some text for.
# it includes configuration options to customize how exactly we can generate tests
# It is provided in our web side of our applications
# For instance, `conversation_id`, `pdf_id`, `metadata`, and `streaming flag`.

# 1) Scope the "Retriever"
# `build_chat` will build a retriever for us.
# `chat_args` is implemented to customize the retriever in some way.
# In our case, by using "pdf_id", we can scope the retriever.
def build_chat(chat_args: ChatArgs):
    # Now we got retriever from pincone with "pdf_id".
    retriever =  build_retriever(chat_args)

    # After step 1), 2), 3)
    llm = build_llm(chat_args)
    memory = build_memory(chat_args)

    # 2) With using streaming
    # return StreamingConversationalRetrievalChain(
    #     llm=llm,
    #     memory=memory,
    #     retriever=retriever
    # )

    # ----------------------- 
    # 1) Next week I need to fix network error from the code below
    # 2) Review 111 again about Thread and Flask issue
    # 3) go to lecture 112
    # ------------------------

    # 1) Without streaming
    # we are going use class method `from_llm`
    # but it is not using `streaming`.

    return ConversationalRetrievalChain.from_llm(
        llm=llm,
        memory=memory,
        retriever=retriever,
    )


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

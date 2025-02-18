from app.chat.redis import client
import random


def random_component_by_score(component_type, component_map):
    # Make sure component_type is 'llm', 'retriever', and 'memory'
    if component_type not in ["llm", "retriever", "memory"]:
        # We can raise different errors like KeyError
        raise ValueError("Invalid component type")

    # From redis, get the hash containing the sum total scores for the given component_type
    # It is lik # In the terminal, 127.0.0.1:6379> HGETALL llm_score_values
    # Then we can get values saved for `llm_score_values`.
    values = client.hgetall(f"{component_type}_score_values")

    # From redis, get ths hash containing the number of times each component has been voted on
    counts = client.hgetall(f"{component_type}_score_count")

    print("values:", values, ", counts:", counts)
    # Get all the valid component names from the component map
    """
        print("names ###################:", names)
        
        Key Characteristics of dict_keys:
        It is not a list, but a view of the dictionary’s keys.
        It reflects changes in the dictionary dynamically.
        It supports iteration but does not support list-specific operations like indexing (keys_view[0] will raise an error).
        
        Example of Dynamic Update:
        data["pinecone_4"] = 40
        print(keys_view)  # Output: dict_keys(['pinecone_1', 'pinecone_2', 'pinecone_3', 'pinecone_4'])
        
        
        print("names2 ###################:", list(names))
        Key Characteristics of list:
        It is a standalone collection that does not update when the dictionary changes.
        Supports indexing, slicing, and list operations (keys_list[0] works).
        It does not reflect changes in the dictionary.
    """
    
    names = component_map.keys()
    avg_scores = {}

    # Loop over those valid names and use them to calculate the average score
    # Add average score to a dictionary
    for name in names:
        # [IMPORTANT]
        # "1" means default value if get(name) is None
        score = int(values.get(name, 1))
        count = int(counts.get(name, 1))
        avg = score / count
        # average value must be at least 0.1 when it `score` or `count` is 0
        # it is arbitrary way
        avg_scores[name] = max(avg, 0.1)


    print("avg_scores ###############:", avg_scores)
    sum_scores = sum(avg_scores.values())
    random_val = random.uniform(0, sum_scores)
    cumulative = 0

    for name, score in avg_scores.items():
        cumulative += score
        
        if random_val <= cumulative:
            return name

    

# Updating the user score to Redis
def score_conversation(
    conversation_id: str, score: float, llm: str, retriever: str, memory: str
) -> None:
    score = min(max(score, 0), 1)

    # Redis client (Please, find the picture `redis-structure.png`)
    # "llm_score_values" is going to be a reference to dictionaries in Redis
    # "llm": we would like to see "llm" value like "gpt-4" or "gpt3.5-turbo" inside "llm_score_values"
    # "score": we are putting in
    # "hincrby": stands for hash imcrement by. We are trying to increment the numbers stored inside of one these hashes.
    #            we are increments by `score`
    # The default value is `0`
    client.hincrby("llm_score_values", llm, score)
    # It is always 1
    client.hincrby("llm_score_count", llm, 1)

    client.hincrby("retriever_score_values", retriever, score)
    client.hincrby("retriever_score_count", retriever, 1)

    client.hincrby("memory_score_values", memory, score)
    client.hincrby("memory_score_count", memory, 1)

    # [IMPORTANT]
    # In UI, click upvote, and downvote several times. (will need to refresh the page)

    # Open the third terminal in vscode
    # type `redis-cli`
    # In the terminal, 127.0.0.1:6379> HGETALL llm_score_values
    # Then we can get values saved for `llm_score_values` above like:
    
    # 1) "gpt-3.5-turbo"
    # 2) "1"
    # 3) "gpt-4"
    # 4) "2"


    """
    This function interfaces with langfuse to assign a score to a conversation, specified by its ID.
    It creates a new langfuse score utilizing the provided llm, retriever, and memory components.
    The details are encapsulated in JSON format and submitted along with the conversation_id and the score.

    :param conversation_id: The unique identifier for the conversation to be scored.
    :param score: The score assigned to the conversation.
    :param llm: The Language Model component information.
    :param retriever: The Retriever component information.
    :param memory: The Memory component information.

    Example Usage:

    score_conversation('abc123', 0.75, 'llm_info', 'retriever_info', 'memory_info')
    """


def get_scores():
    aggregate = {"llm": {}, "retriever": {}, "memory": {}}

    for component_type in aggregate.keys():
        values = client.hgetall(f"{component_type}_score_values")
        counts = client.hgetall(f"{component_type}_score_count")

        names = values.keys()

        for name in names:
            score = int(values.get(name, 1))
            count = int(counts.get(name, 1))
            avg = score / count
            aggregate[component_type][name] = [avg]

    return aggregate


    """
    Retrieves and organizes scores from the langfuse client for different component types and names.
    The scores are categorized and aggregated in a nested dictionary format where the outer key represents
    the component type and the inner key represents the component name, with each score listed in an array.

    The function accesses the langfuse client's score endpoint to obtain scores.
    If the score name cannot be parsed into JSON, it is skipped.

    :return: A dictionary organized by component type and name, containing arrays of scores.

    Example:

        {
            'llm': {
                'chatopenai-3.5-turbo': [score1, score2],
                'chatopenai-4': [score3, score4]
            },
            'retriever': { 'pinecone_store': [score5, score6] },
            'memory': { 'persist_memory': [score7, score8] }
        }
    """

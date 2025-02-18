# We need to set this to Read and modify data that is stored inside of Redis server (not for worker)
# We will use it to implement Score which is from upvote and downvote of  UI.
import os
import redis

client = redis.Redis.from_url(
  os.environ["REDIS_URI"],
  # By default, Redis sends our application, all the information stored inside database as series of bytes
  # and we kind of work with it in Python as a series of bytes.
  # So it is going to take the series of bytes and automatically decode it into string to us.
  decode_responses=True,
)
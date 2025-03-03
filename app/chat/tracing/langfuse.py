# making making client
import os
from langfuse.client import Langfuse

langfuse = Langfuse(
  public_key=os.environ["LANGFUSE_PUBLIC_KEY"],
  secret_key=os.environ["LANGFUSE_SECRET_KEY"],
  # where to send all this information off to
  # By default it is going to send the info to the LangFuse's official hosted platform
  # Then we are going to put in one additional key argument
  host="https://us.cloud.langfuse.com"
)

# We are going to use callback function to send data to LangFuse in each component step in `overal_workflow_app.png`

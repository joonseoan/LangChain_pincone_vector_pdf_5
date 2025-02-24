# making making client
import os
from langfuse.client import Langfuse

langfuse = Langfuse(
  public_key="pk-lf-08fdadd2-81b4-4d01-a9f9-e9dcff8131d6",
  secret_key="sk-lf-d056c78e-aaf6-4e0f-a9fc-dcebe7c36c24",
  # where to send all this information off to
  # By default it is going to send the info to the LangFuse's official hosted platform
  # Then we are going to put in one additional key argument
  host="https://us.cloud.langfuse.com"
)

# We are going to use callback function to send data to LangFuse in each component step in `overal_workflow_app.png`

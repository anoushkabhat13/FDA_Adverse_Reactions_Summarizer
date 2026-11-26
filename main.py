from smolagents import CodeAgent, OpenAIServerModel
from tools import normalize_drug_name, query_openfda_events, check_fda_label_interactions
#import environment variables from .env file
from dotenv import load_dotenv
import os

load_dotenv()

# Use a strong code-capable model via Hugging Face Inference API
model = OpenAIServerModel(
    model_id="openrouter/free",  # Or pick a specific free/paid model slug
    api_base="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    flatten_messages_as_text=True
)

agent = CodeAgent(
    tools=[
        normalize_drug_name,
        query_openfda_events,
        check_fda_label_interactions,
    ],
    model=model,
    additional_authorized_imports=["collections", "statistics"],
    max_steps=8,
)

query = """
Analyze safety signals for a patient taking Keytruda and Eliquis.
1. Normalize both drug names.
2. Pull the last 100 FAERS adverse event reports for each and compute the top 5 most frequent reactions and percentage of serious outcomes.
3. Check their FDA drug interaction labels to see if either label warns against co-administration with the other drug class.
"""

result = agent.run(query)

print(result)
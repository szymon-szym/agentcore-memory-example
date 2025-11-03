import os
import json
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent
from strands.models import BedrockModel
from dotenv import load_dotenv

from bedrock_agentcore.memory.integrations.strands.config import (
    AgentCoreMemoryConfig,
    RetrievalConfig,
)
from bedrock_agentcore.memory.integrations.strands.session_manager import (
    AgentCoreMemorySessionManager,
)
from boto3 import Session

load_dotenv()

REGION = "us-east-1"
MODEL_ID = "amazon.nova-pro-v1:0"
MEMORY_ID = os.getenv("BEDROCK_AGENTCORE_MEMORY_ID")

app = BedrockAgentCoreApp()

session = Session(region_name=REGION)

model = BedrockModel(model_id=MODEL_ID, boto_session=session)


@app.entrypoint
def invoke(payload, context):
    app.logger.info("context: %s", str(context))
    app.logger.info("payload: %s", json.dumps(payload))

    headers = getattr(context, "request_headers", {}) or {}

    app.logger.info("headers: %s", str(headers))

    actor_id = headers.get(
        "x-amzn-bedrock-agentcore-runtime-custom-actorid", "default_actor"
    )

    session_id = getattr(context, "session_id", None)

    prompt = payload.get("prompt", "")

    app.logger.info("Session ID: %s", session_id)
    app.logger.info("Actor ID: %s", actor_id)
    app.logger.info("Region: %s", REGION)
    app.logger.info("Memory ID: %s", MEMORY_ID)
    app.logger.info("Prompt: %s", prompt)

    session_manager = None
    if MEMORY_ID:
        session_manager = AgentCoreMemoryConfig(
            memory_id=MEMORY_ID,
            session_id=session_id or "default",
            actor_id=actor_id,
            retrieval_config={
                f"/users/{actor_id}/facts": RetrievalConfig(
                    top_k=3, relevance_score=0.5
                ),
                f"/users/{actor_id}/preferences": RetrievalConfig(
                    top_k=3, relevance_score=0.5
                ),
            },
        )
        session_manager = AgentCoreMemorySessionManager(session_manager, REGION)

    agent = Agent(
        model=model,
        session_manager=session_manager,
        system_prompt="""
        You are a helpful assistant. Your task is to support bank clients with their queries and concerns.
        Stay cohesive and return short answers.
    """,
        tools=[],
    )

    result = agent(prompt)

    return {"response": result.message.get("content", [{}])[0].get("text", str(result))}


if __name__ == "__main__":
    app.run()

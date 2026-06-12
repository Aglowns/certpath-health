"""
Run the CertPath Health orchestrator workflow via the Azure AI Projects API.

Before running:
    pip install "azure-ai-projects>=2.1.0"

Set your Foundry project endpoint as an environment variable (do not hardcode it):
    export PROJECT_ENDPOINT="https://<your-foundry-resource>.services.ai.azure.com/api/projects/certpath-health"

Authentication uses DefaultAzureCredential (your Azure login / managed identity) —
no API keys are stored in this file.
"""
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import ResponseStreamEventType

endpoint = os.environ["PROJECT_ENDPOINT"]

project_client = AIProjectClient(
    endpoint=endpoint,
    credential=DefaultAzureCredential(),
)

with project_client:
    workflow = {
        "name": "certpath-orchestrator",
        "version": "2",
    }

    openai_client = project_client.get_openai_client()
    conversation = openai_client.conversations.create()
    print(f"Created conversation (id: {conversation.id})")

    stream = openai_client.responses.create(
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": workflow["name"], "type": "agent_reference"}},
        input="Review certification readiness for TEAM-A.",
        stream=True,
        metadata={"x-ms-debug-mode-enabled": "1"},
    )

    for event in stream:
        if event.type == ResponseStreamEventType.RESPONSE_OUTPUT_TEXT_DONE:
            print("\t", event.text)
        elif event.type == ResponseStreamEventType.RESPONSE_OUTPUT_ITEM_ADDED and event.item.type == "workflow_action":
            print(f"********************************\nActor - '{event.item.action_id}':")
        elif event.type == ResponseStreamEventType.RESPONSE_OUTPUT_ITEM_DONE and event.item.type == "workflow_action":
            print(f"Workflow item '{event.item.action_id}' is '{event.item.status}' "
                  f"(previous item: '{event.item.previous_action_id}')")
        elif event.type == ResponseStreamEventType.RESPONSE_OUTPUT_TEXT_DELTA:
            print(event.delta)
        else:
            print(f"Unknown event: {event}")

    openai_client.conversations.delete(conversation_id=conversation.id)
    print("Conversation deleted")

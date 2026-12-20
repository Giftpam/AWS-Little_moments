import logging
import os

import boto3


logger = logging.getLogger(__name__)

# Keeps answers short and cheap. Raise only if stories get cut off.
MAX_OUTPUT_TOKENS = 600



def build_prompt(title, captions):
    caption_lines = "\n".join(f"- {caption}" for caption in captions)

    return (
        "You are writing a short, warm holiday story for a shared memory capsule.\n\n"
        f"Capsule title: {title}\n\n"
        "Memories contributed by participants (one caption per photo):\n"
        f"{caption_lines}\n\n"
        "Rules:\n"
        "- Include every memory caption in the story, preserving its key details.\n"
        "- Do not invent people, places, activities, or events.\n"
        "- Do not replace specific memories with unrelated details.\n"
        "- Keep the story between 150 and 250 words when possible.\n"
        "- Use a warm, festive tone.\n"
        "- Start with a suitable title, followed by the story.\n"
    )


class BedrockStoryClient:
    """Thin wrapper around the Bedrock Runtime Converse API."""

    def __init__(self, model_id, region_name, runtime_client=None):
        self.model_id = model_id
        self.runtime_client = runtime_client or boto3.client(
            "bedrock-runtime",
            region_name=region_name,
        )

    def generate(self, title, captions):
        response = self.runtime_client.converse(
            modelId=self.model_id,
            messages=[
                {
                    "role": "user",
                    "content": [{"text": build_prompt(title, captions)}],
                }
            ],
            inferenceConfig={
                "maxTokens": MAX_OUTPUT_TOKENS,
                "temperature": 0.7,
            },
        )

        # Converse returns: output -> message -> content -> [ {text: ...} ]
        content_blocks = response["output"]["message"]["content"]
        text = "".join(
            block.get("text", "") for block in content_blocks
        ).strip()

        if not text:
            raise ValueError("Bedrock returned an empty story")

        return text


def create_story_client_from_env():
    """
    Returns a BedrockStoryClient if BEDROCK_MODEL_ID is set, otherwise None.

    When None, StoryService uses its template story. This lets the app run
    without AWS configured.
    """
    model_id = os.getenv("BEDROCK_MODEL_ID")

    if not model_id:
        logger.info("BEDROCK_MODEL_ID not set; using template stories.")
        return None

    region_name = os.getenv("AWS_REGION", "ap-south-1")
    logger.info("Using Bedrock model %s in %s.", model_id, region_name)

    return BedrockStoryClient(model_id=model_id, region_name=region_name)

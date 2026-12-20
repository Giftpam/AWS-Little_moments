import logging


logger = logging.getLogger(__name__)


class StoryService:

    def __init__(self, ai_client=None):
        # ai_client is a BedrockStoryClient, or None to always use the template.
        self.ai_client = ai_client

    def generate_story(self, capsule, memories):
        if not memories:
            raise ValueError("No memories available to generate a story")

        title = capsule.name

        captions = [
            memory["caption"].strip()
            for memory in memories
            if isinstance(memory.get("caption"), str)
            and memory["caption"].strip()
        ]

        if not captions:
            raise ValueError("No valid memory captions available")

        if self.ai_client is not None:
            try:
                return self.ai_client.generate(title, captions)
            except Exception:
                # The capsule stays as it is. The participant still gets a
                # story, so the demo doesn't stop if AWS is unavailable.
                logger.exception(
                    "Bedrock story generation failed; using template fallback."
                )

        return self._template_story(title, captions)

    def _template_story(self, title, captions):
        memory_text = "\n".join(
            f"- {caption}" for caption in captions
        )

        return (
            f"Our Little Moments: {title}\n\n"
            f"Every special moment tells a story. "
            f"Here is what made this capsule memorable:\n\n"
            f"{memory_text}\n\n"
            f"Together, these moments became memories "
            f"worth keeping forever."
        )

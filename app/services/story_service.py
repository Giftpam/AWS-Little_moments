
class StoryService:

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

        memory_text = "\n".join(
            f"- {caption}" for caption in captions
        )

        story = (
            f"Our Little Moments: {title}\n\n"
            f"Every special moment tells a story. "
            f"Here is what made this capsule memorable:\n\n"
            f"{memory_text}\n\n"
            f"Together, these moments became memories "
            f"worth keeping forever."
        )

        return story

"""LongBench v4 control with an explicit connected-paragraph prose instruction."""
from .checked_paper_memory import AutomaticPaperJSONMemory, AutomaticPaperProseMemory
from .components import Message

VERSION = "qasper-paragraph-json-v1"
BULLETS = "Use terse bullet notes."
PARAGRAPHS = ("Write connected prose in short paragraphs and complete sentences. "
              "Do not use bullet lists, numbered lists, or JSON.")


class ParagraphWriter(AutomaticPaperProseMemory):
    __slots__ = ()

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version": VERSION}

    def _messages(self, previous_rendered, chunk, limit):
        system, user = super()._messages(previous_rendered, chunk, limit)
        if system.content.count(BULLETS) != 1 or not user.content.endswith(BULLETS):
            raise ValueError("historical writer format clause changed")
        # The source and previous state can themselves contain the historical instruction.
        return (Message(system.role, system.content.replace(BULLETS, PARAGRAPHS)),
                Message(user.role, user.content.removesuffix(BULLETS) + PARAGRAPHS))


WRITERS = {"prose": ParagraphWriter, "json": AutomaticPaperJSONMemory}

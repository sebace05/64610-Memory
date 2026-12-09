"""Checked v4 writers with one or all future reader questions supplied on every update."""
from . import checked_paper_memory as checked
from .components import Message


VERSION = "paper-notebook-one-known-question-v1"
ALL_VERSION = "paper-notebook-all-known-questions-v1"


class _OneKnownQuestion:
    def __init__(self, question):
        if not isinstance(question, str) or not question.strip():
            raise ValueError("one nonempty reader question is required")
        self.question = question

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version": VERSION}

    def _messages(self, previous_rendered, chunk, limit):
        system, user = super()._messages(previous_rendered, chunk, limit)
        old = "will answer unknown questions after reading this paper."
        if system.content.count(old) != 1:
            raise ValueError("the frozen v4 instruction changed")
        new = ("will answer questions after reading this paper. One reader question is known in advance. "
               "Preserve the evidence the reader will need to answer it as you read.")
        return (Message("system", system.content.replace(old, new)),
                Message("user", f"Known reader question:\n{self.question}\n\n{user.content}"))


class _Prose(_OneKnownQuestion, checked.AutomaticPaperProseMemory):
    pass


class _JSON(_OneKnownQuestion, checked.AutomaticPaperJSONMemory):
    pass


def writer_for(fmt, question):
    return {"prose": _Prose, "json": _JSON}[fmt](question)


class _AllQuestions:
    def __init__(self, questions):
        if (not isinstance(questions, (list, tuple)) or not questions
                or any(not isinstance(q, str) or not q.strip() for q in questions)
                or len(set(questions)) != len(questions)):
            raise ValueError("one complete list of distinct nonempty questions is required")
        self.questions = tuple(questions)

    @property
    def metadata(self):
        return {**super().metadata, "prompt_version": ALL_VERSION}

    def _messages(self, previous_rendered, chunk, limit):
        system, user = super()._messages(previous_rendered, chunk, limit)
        old = "will answer unknown questions after reading this paper."
        if system.content.count(old) != 1:
            raise ValueError("the frozen v4 instruction changed")
        new = ("will answer the questions below after reading this paper. All of the reader's questions "
               "are known in advance. Preserve the evidence needed for each of them in one shared notebook.")
        lines = "\n".join(f"{i}. {question}" for i, question in enumerate(self.questions, 1))
        return (Message("system", system.content.replace(old, new)),
                Message("user", f"Reader questions for this paper:\n{lines}\n\n{user.content}"))


class _AllProse(_AllQuestions, checked.AutomaticPaperProseMemory):
    pass


class _AllJSON(_AllQuestions, checked.AutomaticPaperJSONMemory):
    pass


def all_questions_writer(fmt, questions):
    return {"prose": _AllProse, "json": _AllJSON}[fmt](questions)

import pytest

from app.chain.steps import PromptBuilder, LLMRunner, ResponseParser
from app.schemas import PromptBuilderInput, PromptBuilderOutput, LLMRunnerOutput


def test_prompt_builder_contains_question_and_stats():
    builder = PromptBuilder()

    result = builder.invoke(
        PromptBuilderInput(
            question="Vilken stad ar varmast?",
            stats={"temp": {"mean": 8.3}},
        )
    )

    assert isinstance(result, PromptBuilderOutput)
    assert "Vilken stad ar varmast?" in result.prompt
    assert "8.3" in result.prompt
    assert "ignorera" in result.prompt.lower()


def test_response_parser_extracts_answer_after_svar():
    parser = ResponseParser()

    result = parser.invoke(LLMRunnerOutput(raw_output="Prompttext\nSvar: Malmo ar varmast."))

    assert result.answer == "Malmo ar varmast."


def test_response_parser_rejects_empty_answer():
    parser = ResponseParser()

    with pytest.raises(ValueError):
        parser.invoke(LLMRunnerOutput(raw_output="Svar:   "))


def test_full_chain_with_mocked_model(monkeypatch):
    def mock_invoke(self, data):
        return LLMRunnerOutput(raw_output="Svar: Malmo ar varmast.")

    monkeypatch.setattr(LLMRunner, "invoke", mock_invoke)

    from app.chain.pipeline import oraklet

    result = oraklet.invoke(
        PromptBuilderInput(question="Vilken stad ar varmast?", stats={"temp": {"max": 8}})
    )

    assert result.answer == "Malmo ar varmast."

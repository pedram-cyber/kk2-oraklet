from app.chain.steps import PromptBuilder, LLMRunner, ResponseParser

# Sammansatt kedja: PromptBuilder | LLMRunner | ResponseParser
oraklet = PromptBuilder() | LLMRunner() | ResponseParser()

import json
from abc import ABC, abstractmethod
from typing import Dict, Any

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        pass

class DummyLLMProvider(LLMProvider):
    """A dummy provider for demonstration/testing without an API key."""
    def generate(self, prompt: str) -> str:
        # Simple heuristic to determine output
        if "update" in prompt.lower() or "improve" in prompt.lower():
            return json.dumps({
                "action": "update_skill",
                "skill": "determined-from-context",
                "reason": "New solution improves existing procedure based on reflection."
            })
        elif "ignore" in prompt.lower():
            return json.dumps({
                "action": "ignore",
                "skill": "",
                "reason": "No reusable knowledge extracted."
            })
        else:
            return json.dumps({
                "action": "create_skill",
                "skill": "new-skill",
                "reason": "New reusable knowledge found."
            })

class ReflectionEngine:
    def __init__(self, provider: LLMProvider):
        self.provider = provider

    def reflect(self, problem: str, solution: str, files_changed: str, commands_used: str, user_feedback: str) -> Dict[str, Any]:
        prompt = f"""
        Analyze the following completed task session and determine if a new skill should be created, an existing skill updated, or if the session should be ignored.

        Problem: {problem}
        Solution: {solution}
        Files Changed: {files_changed}
        Commands Used: {commands_used}
        User Feedback: {user_feedback}

        Return your analysis as structured JSON with the following keys:
        - action: "create_skill", "update_skill", or "ignore"
        - skill: the name of the skill to create or update (empty string if ignore)
        - reason: a brief explanation of your decision
        """

        response_text = self.provider.generate(prompt)

        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Fallback for parsing failure
            return {
                "action": "ignore",
                "skill": "",
                "reason": "Failed to parse LLM output."
            }

# Default instance for the app to use
reflection_engine = ReflectionEngine(DummyLLMProvider())

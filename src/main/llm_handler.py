from openai import OpenAI, OpenAIError
from src.main.config import Config

class LLMHandler:
    """
    Handles interactions with the Large Language Model (LLM) to get remediation suggestions.
    """

    def __init__(self):
        """
        Initializes the LLMHandler with the API key from the configuration.
        """
        self.api_key = Config.LLM_API_KEY
        if not self.api_key:
            raise ValueError("LLM_API_KEY must be set in the environment.")

        try:
            self.client = OpenAI(api_key=self.api_key)
        except Exception as e:
            print(f"Error initializing OpenAI client: {e}")
            raise

    def get_remediation_suggestion(self, prompt: str) -> str:
        """
        Gets a remediation suggestion from the LLM based on the provided prompt.

        Args:
            prompt: The prompt to send to the LLM.

        Returns:
            A string containing the suggested remediation command.

        Raises:
            Exception: If the API call to the LLM fails.
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,
                max_tokens=100,
                top_p=1.0,
                frequency_penalty=0.0,
                presence_penalty=0.0,
            )

            suggestion = response.choices[0].message.content.strip()

            # Clean up the output, as LLMs can sometimes add extra formatting
            if suggestion.startswith("`") and suggestion.endswith("`"):
                suggestion = suggestion.strip("`")
                # Handle cases like ```bash ... ```
                if "\n" in suggestion:
                    suggestion = suggestion.splitlines()[1] if len(suggestion.splitlines()) > 1 else suggestion

            return suggestion

        except OpenAIError as e:
            print(f"Error from OpenAI API: {e}")
            raise
        except Exception as e:
            print(f"An unexpected error occurred while getting remediation suggestion: {e}")
            raise

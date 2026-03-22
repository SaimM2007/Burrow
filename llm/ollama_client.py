import ollama
from typing import Generator


class OllamaClient:
    def __init__(self, model: str, base_url: str, temperature: float = 0.7):
        self.model = model
        self.temperature = temperature
        self.client = ollama.Client(host=base_url)

    def chat(self, messages: list[dict], stream: bool = False) -> str | Generator:
        response = self.client.chat(
            model=self.model,
            messages=messages,
            options={"temperature": self.temperature},
            stream=stream,
        )
        if stream:
            return response
        return response["message"]["content"]

    def generate(self, prompt: str, system: str = "") -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages)

    def stream_generate(self, prompt: str, system: str = "") -> Generator:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return self.chat(messages, stream=True)

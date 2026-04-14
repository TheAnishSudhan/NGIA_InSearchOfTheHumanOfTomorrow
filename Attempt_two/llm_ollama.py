# llm_ollama.py
import os, requests, json

class LLMOllama:
    def __init__(self, model_name="llama3:8b", temperature=0.8, ollama_url=None):
        self.model_name = model_name
        self.temperature = temperature
        self.url = ollama_url or os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")

    def generate(self, system_prompt, user_prompt, max_tokens=512, temperature=None):
        # Build messages in Chat format
        temp = self.temperature if temperature is None else temperature
        messages = [
            {"role":"system", "content": system_prompt},
            {"role":"user", "content": user_prompt}
        ]
        payload = {"model": self.model_name, "messages": messages, "temperature": temp, "max_tokens": max_tokens, "stream": False}
        r = requests.post(self.url, json=payload, timeout=120)
        r.raise_for_status()
        # print(r.text)
        # print("WOAAAH")
        data = r.json()
        # Ollama returns data["message"]["content"]
        content = data.get("message", {}).get("content")
        if content is None:
            # fallback: stringify full data
            content = json.dumps(data)
        return content

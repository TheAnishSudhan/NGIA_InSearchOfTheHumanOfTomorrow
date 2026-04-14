"""
Agent wrapper + simple MockLLM and OpenAI adapter stub.
The interface: LLM.generate(prompt_dict) -> text
"""

import json
import random
import time
import requests

# llm_ollama.py
import requests

class LLMOllama:
    def __init__(self, model_name="llama3:8b", temperature=0.7):
        self.model_name = model_name
        self.temperature = temperature
        self.url = "http://localhost:11434/api/chat"

    def chat(self, messages):
        """
        messages: list of dicts like [{"role": "system", "content": ...}, ...]
        """
        payload = {
            "model": self.model_name,
            "messages": messages,
            "options": {
                "temperature": self.temperature
            }
        }
        response = requests.post(self.url, json=payload)
        response.raise_for_status()
        data = response.json()

        # Ollama returns streaming tokens in some modes, or just "message" in others
        if isinstance(data, dict) and "message" in data:
            return data["message"]["content"]
        else:
            # If streaming mode enabled, content may come in chunks
            chunks = [d["message"]["content"] for d in data if "message" in d]
            return "".join(chunks)

class MockLLM:
    def __init__(self, seed=0):
        random.seed(seed)

    def generate(self, system_prompt, user_prompt, max_tokens=300, temperature=0.3):
        # Very simple mock behaviour: echo role + small templated reply
        # For more realism, you can expand templates.
        role_hint = system_prompt.split("\n", 1)[0][:60]
        choices = [
            f"Thanks — I agree with the approach. I suggest adding a clause on data minimisation (max retention 30 days).",
            f"I have concerns about the costs. Could we consider anonymisation rather than strict deletion?",
            f"From a legal perspective, the draft needs a clause on citizen redress and audit logs.",
            f"I support transparency: require public dashboards of sensor usage and automated decision logs.",
            f"Could we add a sunset review in 12 months to evaluate impact?"
        ]
        body = random.choice(choices)
        # sometimes produce a policy snippet
        if random.random() < 0.2:
            body += "\n\nProposed text:\n'Operators must ensure data is pseudonymised before storage, barring operational exceptions.'"
        time.sleep(0.1)
        return body

class LLMOpenAI:
    def __init__(self, api_key):
        from openai import OpenAI
        
        client = OpenAI(api_key=api_key)

    def generate(self, system_prompt, user_prompt, max_tokens=400, temperature=0.0):
        # Minimal wrapper — adapt parameters to your model
        from openai import OpenAI
        
        client = OpenAI(api_key=api_key)
        messages = [
            {"role":"system", "content": system_prompt},
            {"role":"user", "content": user_prompt}
        ]
        rsp = client.chat.completions.create(model="gpt-4o-mini", messages=messages,
        max_tokens=max_tokens, temperature=temperature)
        return rsp.choices[0].message.content

class Agent:
    def __init__(self, meta, llm):
        self.meta = meta
        self.llm = llm
        self.id = meta["id"]
        self.name = meta.get("name", self.id)
        self.memory = []  # simple turn memory

    def _build_prompt(self, context):
        # system prompt from meta and short context summary
        system_prompt = self.meta["system_prompt"]
        # Build a human-like instruction: remind agent it's interacting with humans
        intro = "\n\nCONTEXT:\n"
        intro += f"Recent messages (last 8):\n"
        for m in context["recent_messages"][-8:]:
            intro += f"- {m['sender']}: {m['text']}\n"
        intro += "\nAttachments:\n" + (context.get("attachments") or "")
        user_prompt = intro + "\n\nYour task: respond to the meeting. Keep human-like tone."
        return system_prompt, user_prompt

    def act(self, context):
        system_prompt, user_prompt = self._build_prompt(context)
        text = self.llm.generate(system_prompt=system_prompt, user_prompt=user_prompt)
        # simple action detection: if contains 'Proposed text:' -> propose_doc
        action_type = "speak"
        if "Proposed text:" in text or text.lower().startswith("proposed text"):
            action_type = "propose_document"
        return {"text": text, "action_type": action_type}

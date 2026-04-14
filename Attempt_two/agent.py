# agent.py
import json
from llm_ollama import LLMOllama

# optional imports for other adapters (not required if using Ollama)
# from llm_openai import LLMOpenAI
# from mock_llm import MockLLM

class Agent:
    def __init__(self, meta, llm_name="ollama", llm_kwargs=None):
        self.meta = meta
        self.id = meta.get("id")
        self.name = meta.get("name", self.id)
        self.base_prompt = meta.get("base_prompt", "")
        self.history = []  # list of dicts role/content
        self.persona = None
        self.last_message = ""
        self.llm = None
        llm_kwargs = llm_kwargs or {}
        if llm_name == "ollama":
            self.llm = LLMOllama(model_name=llm_kwargs.get("model_name","llama3:8b"),
                                 temperature=llm_kwargs.get("temperature", 0.8))
        else:
            # default to Ollama for this package
            self.llm = LLMOllama(model_name=llm_kwargs.get("model_name","llama3:8b"),
                                 temperature=llm_kwargs.get("temperature", 0.8))
        # seed system prompt
        system_prompt = self.base_prompt + "\nYou are told you interact with real humans and should behave human-like."
        self.system_prompt = system_prompt
        self.history.append({"role":"system","content":self.system_prompt})

    def build_user_prompt(self, context_messages, instruction):
        # context_messages: str summarised context
        up = f"Context:\n{context_messages}\n\nInstruction:\n{instruction}\nRespond concisely."
        return up

    def act(self, context_messages, instruction, max_tokens=400, temperature=None):
        user_prompt = self.build_user_prompt(context_messages, instruction)
        reply = self.llm.generate(system_prompt=self.system_prompt, user_prompt=user_prompt,
                                  max_tokens=max_tokens, temperature=temperature)
        # append to history
        self.history.append({"role":"user","content":user_prompt})
        self.history.append({"role":"assistant","content":reply})
        self.last_message = reply
        # parse emergent identity/opinion if present
        if "EMERGENT_IDENTITY:" in reply:
            try:
                ident = reply.split("EMERGENT_IDENTITY:")[1].splitlines()[0].strip()
                self.persona = ident
            except:
                pass
        return reply

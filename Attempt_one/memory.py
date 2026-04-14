"""
Simple memory stub: short-term token-limited memory and a placeholder vector store.
For a production run, swap with real vector DB (FAISS, Pinecone).
"""

class SimpleMemory:
    def __init__(self, max_turns=12):
        self.max_turns = max_turns
        self.history = []

    def add(self, msg):
        self.history.append(msg)
        if len(self.history) > self.max_turns:
            self.history.pop(0)

    def get_recent(self):
        return self.history[:]

class VectorStoreStub:
    def __init__(self):
        self.store = []

    def add(self, doc):
        self.store.append(doc)

    def query(self, q, k=3):
        # naive substring match
        return [d for d in self.store if q.lower() in d.lower()][:k]

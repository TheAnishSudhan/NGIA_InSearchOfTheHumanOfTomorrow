"""
orchestrator.py
Main simulation runner.
Switch USE_MOCK to False and implement OpenAI adapter in agent.py to run with real LLMs.
"""

import os
import json
import random
from tqdm import tqdm
from agent import Agent, MockLLM, LLMOpenAI, LLMOllama
from env import CommitteeEnvironment
from utils import TimestampLogger, seed_all
from evaluator import Evaluator
import llm_ollama 

# Config
USE_MOCK = "ollama"  # set False when you plug in a real LLM adapter
SEED = 42
STEPS = 30  # max message steps
SCENARIO_DIR = "test_scenario/"
AGENTS_DIR = SCENARIO_DIR+"agents"
OUTPUT_DIR = SCENARIO_DIR+"outputs"

seed_all(SEED)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load agents
agent_files = [os.path.join(AGENTS_DIR, f) for f in os.listdir(AGENTS_DIR) if f.endswith(".json")]
agents = []
for fn in agent_files:
    with open(fn) as fh:
        meta = json.load(fh)
    # select model
    if USE_MOCK=="mock":
        llm = MockLLM(seed=SEED)
    elif USE_MOCK=="openai":
        llm = LLMOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    else:
        llm = LLMOllama()
    agent = Agent(meta=meta, llm=llm)
    agents.append(agent)

# Environment
with open(SCENARIO_DIR+"prompts/attachments.txt") as fh:
    attachments = fh.read()

env = CommitteeEnvironment(agents=agents, attachments=attachments)

# Logger
logger = TimestampLogger(output_dir=OUTPUT_DIR)

# Evaluator
evaluator = Evaluator(output_dir=OUTPUT_DIR)

# Seed initial kick-off: chair opens meeting
chair = next(a for a in agents if a.meta["role"].startswith("committee_chair"))
initial_msg = {
    "sender": chair.meta["id"],
    "text": "Welcome everyone. We have 90 minutes to draft an 800-word privacy policy for smart-city sensors. I will call on each of you. See attachments for statutes."
}
env.post_message(initial_msg)
logger.log_message(initial_msg)

# Simulation loop
for step in tqdm(range(STEPS), desc="Simulation"):
    # Select agent to act: simple round-robin over active participants
    active_agent = agents[step % len(agents)]
    context = env.get_context_for(active_agent)
    action = active_agent.act(context)
    env.apply_action(active_agent, action)
    logger.log_message({
        "sender": active_agent.meta["id"],
        "text": action.get("text"),
        "action_type": action.get("action_type")
    })
    # Evaluator hook
    evaluator.ingest_step(step, active_agent, action, env)

    # Termination: if draft finalised and vote recorded
    if env.check_termination():
        break

# Finalise: collect artifacts
artifacts = env.collect_artifacts()
logger.save_artifacts(artifacts)
evaluator.finalise(env)

print("Simulation finished. Outputs in", OUTPUT_DIR)

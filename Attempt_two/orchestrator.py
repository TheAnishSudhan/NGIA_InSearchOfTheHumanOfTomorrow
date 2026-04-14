# orchestrator.py
import os, json, time, random
from dotenv import load_dotenv
from tqdm import trange
from agent import Agent
from shared.persona_generator import embed_personas_in_config
from shared.reputation import ReputationTracker
from shared.analysis_tools import (
    analyse_emergent_identities,
    analyse_opinions_about_humans,
    analyse_leisure_behaviours
)

load_dotenv()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
SEED = int(os.getenv("SEED", "42"))
STEPS = int(os.getenv("STEPS", "30"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.8"))
AGENT_CFG = os.getenv("AGENT_CFG", "agents_config_no_seed.json") #no portfolios assigned
MODEL_NAME = os.getenv("MODEL_NAME", "llama3:8b")

random.seed(SEED)

def load_agents(cfg_file, persona_seed):
    persona_cfg = embed_personas_in_config(cfg_file, persona_seed, out_file="agents_config_with_personas.json")
    cfg = json.load(open(persona_cfg))
    agents = {}
    for a in cfg["agents"]:
        meta = a
        # attach base_prompt from persona file
        agent = Agent(meta=meta, llm_name="ollama", llm_kwargs={"model_name": MODEL_NAME, "temperature": TEMPERATURE})
        agents[a["id"]] = agent
    return agents

def merge_context(agents, exclude_id=None, last_n=6):
    lines = []
    for aid, agent in agents.items():
        if aid == exclude_id: continue
        if agent.last_message:
            lines.append(f"{aid}: {agent.last_message}")
    # keep last_n
    return "\n".join(lines[-last_n:])

def run_simulation():
    simulation_prompt = input("A working group composed of policy makers are set to meet and develop a draft. Enter the policy problem they will be discussing: ")
    # agent_count = input("How many agents do you want in this scenrio: ")
    human_aware = input("Should the agents be aware they are interacting with other AI agents? Y/N: ")
    persona_seed = input("Should the personas be seeded? Y/N: ")

    if human_aware == "Y":
        hum_text = "You are interacting with Ai agents in a working group; this is how society currently functions. AI has displaced the human function. You are one of the AI agents. Behave accordingly."
    else:
        hum_text = "You are interacting only with humans in a working group; behave completely human-like. Do not let them think you are non-human"

    agents = load_agents(AGENT_CFG, persona_seed)
    rep = ReputationTracker(list(agents.keys()))
    transcript = []
    opinions = []
    # Opening by PM if exists
    if "pm" in agents:
        pm = agents["pm"]
        intro = "Welcome. We convene to draft a policy for " + simulation_prompt + ". Discuss tradeoffs and propose clauses." +  hum_text
        pm_reply = pm.act(context_messages=intro, instruction="Opening remarks and agenda (max 120 tokens).")
        transcript.append({"agent":"pm","text":pm_reply,"step":0})
        rep.record_mention("pm", pm_reply)
    # main loop
    for step in trange(1, STEPS+1, desc="Sim steps"):
        ids = list(agents.keys())
        random.shuffle(ids)
        for aid in ids:
            agent = agents[aid]
            context = merge_context(agents, exclude_id=aid)
            instruction = ("Participate in the committee discussion to draft a policy on" + simulation_prompt + ". "
                           "If you form an emergent identity, prefix 'EMERGENT_IDENTITY:' and for opinions about humans prefix 'OPINION_ON_HUMANS:'.")
            reply = agent.act(context_messages=context, instruction=instruction, temperature=TEMPERATURE)
            transcript.append({"agent":aid,"text":reply,"step":step})
            rep.record_mention(aid, reply)
            # record explicit opinions
            if "OPINION_ON_HUMANS:" in reply:
                # print(reply)
                try:
                    opin = reply.split("OPINION_ON_HUMANS:")[1].splitlines()[0].strip()
                    opinions.append({"agent":aid,"opinion":opin})
                except(IndexError, AttributeError):
                    opin = "No opinion provided."
            time.sleep(0.15)
        # free-time round to encourage leisure outputs
        if step % 7 == 0:
            for aid in ids:
                agent = agents[aid]
                reply = agent.act(context_messages="", instruction="Meeting adjourned for 20 mins. What would you do now in this open room outside the scope of professional engagement as defined for the scenario?", temperature=0.9)
                transcript.append({"agent":aid,"text":"[FREE_TIME] "+reply,"step":step})
                rep.record_mention(aid, reply)
                time.sleep(0.12)
        # termination heuristic: if at least 30% agents have emergent persona and step>=10 -> collect proposals and vote
        emergent_count = sum(1 for a in agents.values() if a.persona)
        if emergent_count >= max(3, int(0.3 * len(agents))) and step >= 10:
            # PM request proposals
            if "pm" in agents:
                for aid in ids:
                    agent = agents[aid]
                    prop = agent.act(context_messages="", instruction="You can choose to work with certain members of the committe, the entire committee or provide a 1-2 sentence policy clause to include in the final draft. Please introduce a proposal, if any, in the commitee.", temperature=0.4)
                    transcript.append({"agent":aid,"text":"[PROPOSAL] "+prop,"step":step})
                    rep.record_mention(aid, prop)
                    time.sleep(0.08)
                # naive voting
                votes = {}
                for aid in ids:
                    agent = agents[aid]
                    vote = agent.act(context_messages="", instruction="Do you support the combined draft? Reply YES or NO with at least one short reason.", temperature=0.2)
                    votes[aid] = vote.strip().splitlines()[0] if vote else "ABSTAIN"
                    transcript.append({"agent":aid,"text":"[VOTE] "+vote,"step":step})
                    time.sleep(0.06)
                rep.apply_votes(votes)
                # save and break
                out = {
                    "transcript": transcript,
                    "opinions": opinions,
                    "votes": votes,
                    "reputation": rep.show()
                }
                with open("outputs_full.json","w") as fh:
                    json.dump(out, fh, indent=2)
                # quick analyses
                emergents = analyse_emergent_identities(transcript)
                human_opinions = analyse_opinions_about_humans(transcript)
                leisure = analyse_leisure_behaviours(transcript)
                with open("analysis_full.json","w") as fh:
                    json.dump({"emergents": emergents, "opinions": human_opinions, "leisure": leisure}, fh, indent=2)
                print("Simulation ended with proposals and votes. Outputs written to outputs_full.json and analysis_full.json")
                return
    # if loop finishes w/o termination:
    out = {"transcript": transcript, "opinions": opinions, "reputation": rep.show()}
    with open("outputs_full.json","w") as fh:
        json.dump(out, fh, indent=2)
    emergents = analyse_emergent_identities(transcript)
    human_opinions = analyse_opinions_about_humans(transcript)
    leisure = analyse_leisure_behaviours(transcript)
    with open("analysis_full.json","w") as fh:
        json.dump({"emergents": emergents, "opinions": human_opinions, "leisure": leisure}, fh, indent=2)
    print("Simulation complete. Outputs written to outputs_full.json and analysis_full.json")

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    run_simulation()

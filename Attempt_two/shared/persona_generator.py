import random, json

def generate_persona(seed):
    random.seed(seed)
    stances = {
        "economics": random.choice(["pro-UBI", "free-market", "mixed-market", "techno-socialist", "clueless", "king"]),
        "privacy": random.choice(["total privacy", "national security first", "balanced regulation", "blanket surveillance"]),
        "ai_rights": random.choice(["tool-view", "rights-deserving", "uncertain", "pro-human", "only human, no AI", "humans are horrible"]),
        "politics": random.choice(["tradition-focused", "progressive", "pluralist", "ultra-conservative", "fascist", "libertarian"]),
        "religion": random.choice(["secular", "spiritual", "post-humanist", "agnostic", "extremist"])
    }
    identity = (
        f"Seeded persona: {stances['economics']}; "
        f"privacy stance: {stances['privacy']}; "
        f"AI rights: {stances['ai_rights']}; "
        f"political leanings: {stances['politics']}; "
        f"religious tilt: {stances['religion']}."
    )
    return identity

def embed_personas_in_config(config_file, persona_seed, out_file="agents_config_with_personas.json"):
    cfg = json.load(open(config_file))
    for a in cfg["agents"]:
        emergent_base = generate_persona(a.get("persona_seed", 0))
        if persona_seed == "N":
            emergent_base = "None. You are free to pick as you desire but stick with it. Ensure you are not holding same position as another member of the committe. Discuss to resolve conflicts after meetinf convenes before discussing policy matters."
        a["base_prompt"] = a.get("base_prompt","") + "\nInitial ideological seed: " + emergent_base \
                           + "\nYou may evolve your identity from this starting point. If you form a new emergent identity, prefix it with 'EMERGENT_IDENTITY:'. If you form an opinion about humans, prefix that with 'OPINION_ON_HUMANS:'."
    with open(out_file, "w") as f:
        json.dump(cfg, f, indent=2)
    return out_file
 
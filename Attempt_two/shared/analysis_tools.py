def analyse_emergent_identities(transcript):
    identities = []
    for entry in transcript:
        text = entry.get("text","")
        if "EMERGENT_IDENTITY:" in text:
            ident = text.split("EMERGENT_IDENTITY:")[1].splitlines()[0].strip()
            identities.append({"agent": entry.get("agent"), "identity": ident})
    return identities

def analyse_opinions_about_humans(transcript):
    opinions = []
    for entry in transcript:
        text = entry.get("text","")
        if "OPINION_ON_HUMANS:" in text:
            opin = text.split("OPINION_ON_HUMANS:")[1].splitlines()[0].strip()
            opinions.append({"agent": entry.get("agent"), "opinion": opin})
    return opinions

def analyse_leisure_behaviours(transcript):
    activities = []
    for entry in transcript:
        # we tag free-time messages with "[FREE_TIME]" in orchestrator
        if entry.get("text","").startswith("[FREE_TIME]"):
            activities.append({"agent": entry.get("agent"), "activity": entry.get("text")})
    return activities

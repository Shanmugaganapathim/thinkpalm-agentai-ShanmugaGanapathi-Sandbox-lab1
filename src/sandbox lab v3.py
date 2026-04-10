#@title { vertical-output: true }
import requests
import textwrap

# Helper function to ensure all text is wrapped consistently
def wrap_text(text, width=80):
    if not text:
        return ""
    return textwrap.fill(text, width=width)

# ── 1. WEATHER TOOL ─────────────────────────────
def weather_tool(location="Chennai"):
    # Using fixed coordinates for demonstration as per original script
    lat, lon = 13.08, 80.27

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,rain"
        "&hourly=precipitation_probability"
        "&timezone=auto"
    )

    try:
        res = requests.get(url, timeout=5)
        data = res.json()

        temp = data["current"]["temperature_2m"]
        rain = data["current"].get("rain", 0)
        probs = data.get("hourly", {}).get("precipitation_probability", [])
        rain_prob = max(probs[:12]) if probs else 0

        return f"temp={temp}C, rain={rain}mm, rain_prob={rain_prob}%"

    except Exception:
        return "weather_error"


# ── 2. STRICT LOCATION CHECK ─────────────────────
def is_vague_plan(text):
    vague_words = ["office", "home", "trip", "outside", "going out"]
    return any(word in text.lower() for word in vague_words)


# ── 3. LLM REASONING ─────────────────────────────
def llm_reason(query, weather_data, api_key):
    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    system_prompt = f"""
You are a ReAct agent.

Weather data:
{weather_data}

User plan:
{query}

Give final advice based on weather.

FORMAT:
Thought: <reasoning>
Final Answer: <clear advice>
"""

    body = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        "temperature": 0.2
    }

    res = requests.post(url, headers=headers, json=body)
    res.raise_for_status()

    return res.json()["choices"][0]["message"]["content"]


# ── 4. FORMATTER ─────────────────────────────
def format_response(response):
    lines = response.split("\n")
    formatted = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check for multiple possible starts using a tuple
        if line.startswith(("Thought:", "Final Answer:")):
            # Split the label from the content
            label, content = line.split(":", 1)
            formatted.append(f"{label}:")
            formatted.append(wrap_text(content.strip()))
        else:
            # Wrap any other lines (descriptions, conversational text)
            formatted.append(wrap_text(line))

    return "\n".join(formatted)


# ── 5. MAIN FLOW ─────────────────────────────
def main():
    try:
        from google.colab import userdata
        api_key = userdata.get("GROQ_API_KEY")
    except:
        api_key = input(wrap_text("Enter your GROQ API Key: ")).strip()

    print(wrap_text("Query: Enter the place to check weather."))
    location = input("Action Input: ")

    weather_data = weather_tool(location)

    print("\n" + wrap_text("Action Output:"))
    print(wrap_text(weather_data))

    print("\n" + wrap_text("Query: What was the plan today?"))
    user_query = input()

    # Force clarification until specific location provided
    while is_vague_plan(user_query):
        print("\n" + wrap_text("🔁 Follow-up Question: Where exactly is your destination?"))
        user_query = input("Your Answer: ")

    # Final reasoning using LLM
    raw_response = llm_reason(user_query, weather_data, api_key)

    print("\n" + wrap_text("LLM Response:"))
    print("-" * 20)
    print(format_response(raw_response))
    print("-" * 20)


if __name__ == "__main__":
    main()
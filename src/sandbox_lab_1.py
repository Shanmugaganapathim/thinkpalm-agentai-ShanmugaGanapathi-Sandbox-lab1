# ============================================================
#  🤖 ReAct Daily Briefing Agent  |  Google Colab Ready
#  LLM  : Llama 3.3 70B via Groq  (FREE tier — no credit card)
#  Pattern: Thought → Action → Action Input → Observation → Final Answer
#  Tools: WeatherTool · CalendarTool · InspirationTool · CommuteTool
#  Output: Color-coded console log  +  Adaptive Card (IPython.display)
# ============================================================
# SETUP INSTRUCTIONS (one-time — 2 minutes):
#   1. Go to https://console.groq.com → sign up (free, no card needed)
#   2. Dashboard → API Keys → "Create API Key" → copy it (gsk_...)
#   3. In Colab left sidebar → 🔑 Secrets → "+ Add new secret"
#      Name:  GROQ_API_KEY  |  Value: gsk_...  |  Toggle "Notebook access" ON
#   4. Paste this file into a single Colab cell and Run.
# ============================================================

# ── 0. INSTALL DEPENDENCIES ─────────────────────────────────
import subprocess, sys

def _pip(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

_pip("groq")
_pip("requests")

# ── 1. IMPORTS ───────────────────────────────────────────────
import os, json, re, textwrap, requests
from pathlib import Path
from groq import Groq

# ── 2. GOOGLE DRIVE MOUNT ────────────────────────────────────
def mount_drive():
    try:
        from google.colab import drive
        drive.mount("/content/drive", force_remount=False)
        pass  # silent
        return True
    except ModuleNotFoundError:
        pass  # silent
        return False

DRIVE_MOUNTED = mount_drive()
PLANNER_PATH  = Path("/content/drive/MyDrive/daily_planner.json")

# ── 3. DUMMY PLANNER ─────────────────────────────────────────
DUMMY_PLANNER = {
    "date": "2026-04-07",
    "calendar_events": [
        {"time": "09:30 AM", "title": "AgilePoint POC Preparation",
         "type": "Work",    "priority": "High",
         "notes": "Focus on the core workflow modules."},
        {"time": "11:00 AM", "title": "Project Sync with Rajesh",
         "type": "Meeting", "priority": "Medium",
         "notes": "Discuss availability and next sprint goals."},
        {"time": "03:00 PM", "title": "Big Skill Challenge UI Review",
         "type": "Design",  "priority": "High",
         "notes": "Review the Clean Amazon aesthetic implementation."}
    ],
    "tasks": [
        "Convert remaining 5 HTML prototypes to React Native",
        "Finalize NamingConverter script logic",
        "Send project update to Subeesh"
    ]
}

def ensure_planner():
    path = PLANNER_PATH if DRIVE_MOUNTED else Path("/tmp/daily_planner.json")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DUMMY_PLANNER, indent=2))
        pass  # silent
    return path

PLANNER_FILE = ensure_planner()

# ── 4. TOOLS ─────────────────────────────────────────────────

def weather_tool(_=""):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=13.08&longitude=80.27"
        "&daily=rain_sum,showers_sum"
        "&hourly=rain,showers,precipitation,precipitation_probability,apparent_temperature"
        "&current=temperature_2m,is_day,rain,showers,snowfall"
        "&timezone=auto"
    )
    try:
        r = requests.get(url, timeout=10); r.raise_for_status()
        d = r.json()
        cur  = d.get("current", {})
        temp = cur.get("temperature_2m", "N/A")
        isd  = "Day" if cur.get("is_day", 1) else "Night"
        rn   = cur.get("rain", 0)
        sh   = cur.get("showers", 0)
        pp   = d.get("hourly", {}).get("precipitation_probability", [])
        mp   = max(pp[:24]) if pp else 0
        rs   = d.get("daily", {}).get("rain_sum", [0])[0]
        return (f"Temperature: {temp}°C | Time of Day: {isd} | "
                f"Current Rain: {rn} mm | Showers: {sh} mm | "
                f"Max Precipitation Probability (24h): {mp}% | "
                f"Expected Rain Today: {rs} mm")
    except Exception as e:
        return f"WeatherTool Error: {e}"


def calendar_tool(_=""):
    try:
        data   = json.loads(PLANNER_FILE.read_text())
        date   = data.get("date", "Unknown")
        events = data.get("calendar_events", [])
        tasks  = data.get("tasks", [])
        lines  = [f"📅 Date: {date}", "--- Events ---"]
        for ev in events:
            lines.append(f"  {ev['time']} | [{ev['priority']}] {ev['title']} "
                         f"({ev['type']}) — {ev.get('notes','')}")
        lines.append("--- Tasks ---")
        for t in tasks:
            lines.append(f"  • {t}")
        return "\n".join(lines)
    except Exception as e:
        return f"CalendarTool Error: {e}"


def inspiration_tool(_=""):
    try:
        r = requests.get("https://api.adviceslip.com/advice",
                         headers={"Cache-Control": "no-cache"}, timeout=8)
        r.raise_for_status()
        advice = r.json()["slip"]["advice"]
        return f'💡 Daily Thought: "{advice}"'
    except Exception as e:
        return f"InspirationTool Error: {e}"


def commute_tool(context=""):
    reminders = []
    prob_m = re.search(r"Max Precipitation Probability.*?:(\s*)(\d+)%", context)
    rain_m = re.search(r"Expected Rain Today:\s*([\d.]+)\s*mm", context)
    prob   = int(prob_m.group(2))    if prob_m else 0
    rain   = float(rain_m.group(1)) if rain_m else 0.0
    if prob > 30 or rain > 2:
        reminders.append(f"☂️  Carry an umbrella — rain probability {prob}%, expected {rain} mm.")
    if prob > 60:
        reminders.append("🌧️  Heavy rain likely — waterproof your bag and leave early.")
    heavy = ["ui review","design","prototype","rendering","3d","egpu","react native"]
    if any(k in context.lower() for k in heavy):
        reminders.append("🔌 Charge your eGPU/laptop — design/rendering tasks are scheduled.")
    if "meeting" in context.lower() or "sync" in context.lower():
        reminders.append("📹 Test mic and camera before meetings. Silence notifications.")
    if "high" in context.lower():
        reminders.append("🎯 High-priority items today — protect deep-work time early.")
    if not reminders:
        reminders.append("✅ Clear skies ahead. No special reminders for today.")
    return "Commute & Day Reminders:\n" + "\n".join(reminders)


TOOLS = {
    "WeatherTool":     weather_tool,
    "CalendarTool":    calendar_tool,
    "InspirationTool": inspiration_tool,
    "CommuteTool":     commute_tool,
}

TOOL_DESCRIPTIONS = """
WeatherTool:
  Description: Fetches Chennai current weather — temperature and precipitation probability.
  Input: (none — pass empty string)

CalendarTool:
  Description: Reads daily_planner.json from Google Drive — events and tasks.
  Input: (none — pass empty string)

InspirationTool:
  Description: Fetches a random motivational thought from AdviceSlip API.
  Input: (none — pass empty string)

CommuteTool:
  Description: Analyses weather + calendar observations → smart day/commute reminders.
  Input: Combined text from WeatherTool and CalendarTool observations.
""".strip()

# ── 5. SYSTEM PROMPT ─────────────────────────────────────────
SYSTEM_PROMPT = f"""
You are a ReAct (Reasoning + Acting) AI assistant on Llama 3.3 70B.
Answer the user query by reasoning step-by-step, calling tools, observing results,
and repeating until you can write a complete Final Answer.

STRICT FORMAT every iteration:

Thought: <reasoning>
Action: <one of: WeatherTool | CalendarTool | InspirationTool | CommuteTool>
Action Input: <input string or empty>

After ALL four tools have been called, output EXACTLY this structure:

Thought: I now have all the information needed to compose the final briefing.
Final Answer:
<one warm sentence summarising the day>

```json
{{
  "temp": "<e.g. 33°C>",
  "rain_prob": "<e.g. 48%>",
  "rain_mm": "<e.g. 3.2 mm>",
  "events": [
    {{"time": "<HH:MM AM/PM>", "title": "<event title>", "priority": "<High|Medium|Low>"}}
  ],
  "tasks": ["<task 1>", "<task 2>"],
  "inspiration": "<the advice quote, plain text, no surrounding quotes>",
  "reminders": ["<reminder 1>", "<reminder 2>"]
}}
```

RULES:
- Thought before every Action or Final Answer.
- Never fabricate tool results — always call the tool.
- Order: WeatherTool → CalendarTool → InspirationTool → CommuteTool (last).
- The ```json block must be valid JSON. No trailing commas. No comments inside it.
- Fill every field using ONLY data from the tool Observations above.

Available tools:
{{TOOL_DESCRIPTIONS}}
""".strip().replace("{{TOOL_DESCRIPTIONS}}", TOOL_DESCRIPTIONS)

# ── 6. REGEX PARSER ──────────────────────────────────────────
ACTION_RE       = re.compile(r"Action\s*:\s*(.+?)(?:\n|$)",        re.IGNORECASE)
ACTION_INPUT_RE = re.compile(r"Action Input\s*:\s*(.*?)(?:\n|$)",  re.IGNORECASE | re.DOTALL)
FINAL_RE        = re.compile(r"Final Answer\s*:\s*([\s\S]+)",      re.IGNORECASE)

def parse_action(text):
    am = ACTION_RE.search(text)
    im = ACTION_INPUT_RE.search(text)
    return (am.group(1).strip(), im.group(1).strip() if im else "") if am else (None, None)

def parse_final(text):
    m = FINAL_RE.search(text)
    return m.group(1).strip() if m else None

# ── 7. REACT LOOP ────────────────────────────────────────────
def _div(c="─", w=65): return c * w

def log(label, content, color=""):
    pass  # silent — output is the adaptive card only

def run_react_agent(query, client, max_iter=10):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": query},
    ]
    obs_log = ""
    # Show only the user query — clean output
    print("\n📨 Your Query:")
    print(f"   {query}\n")

    for step in range(1, max_iter + 1):
        pass  # iteration marker silenced
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile", messages=messages,
            max_tokens=1024, temperature=0.2)
        out = resp.choices[0].message.content
        log("🧠 LLM OUTPUT", out, "\033[96m")
        messages.append({"role": "assistant", "content": out})

        final = parse_final(out)
        if final:
            log("✅ FINAL ANSWER", final, "\033[92m")
            return final

        action, action_input = parse_action(out)
        if not action:
            log("⚠️  PARSE WARNING", "No Action — nudging LLM.", "\033[91m")
            messages.append({"role": "user", "content": "Continue. Call a tool or write the Final Answer."})
            continue

        log("⚙️  ACTION", f"Tool  : {action}\nInput : {action_input or '(none)'}", "\033[95m")

        fn = TOOLS.get(action)
        if fn is None:
            obs = f"Error: Unknown tool '{action}'. Valid: {list(TOOLS.keys())}"
        else:
            obs = fn(obs_log) if action == "CommuteTool" else fn(action_input)
            obs_log += f"\n\n[{action}]\n{obs}"

        log("👁️  OBSERVATION", obs, "\033[33m")
        messages.append({"role": "user", "content": f"Observation: {obs}\n\nContinue your reasoning."})

    return "⚠️ Agent reached max iterations without a Final Answer."

# ── 8. ADAPTIVE CARD RENDERER ────────────────────────────────

def _parse_briefing(text):
    """
    Extract structured data from the LLM's Final Answer.
    The model is prompted to emit a ```json block — we just json.loads() it.
    Falls back to safe empty defaults if the block is missing or malformed.
    """
    DEFAULTS = dict(
        temp="N/A", rain_prob="N/A", rain_mm="N/A",
        events=[], tasks=[], inspiration="", reminders=[]
    )
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not m:
        return DEFAULTS
    try:
        data = json.loads(m.group(1))
        # Merge with defaults so missing keys never cause a KeyError
        return {**DEFAULTS, **data}
    except json.JSONDecodeError:
        return DEFAULTS


def _rain_color(prob_str):
    try:
        v = int(prob_str.replace("%", ""))
        return "#3b82f6" if v > 60 else ("#f59e0b" if v > 30 else "#10b981")
    except Exception:
        return "#6b7280"


def _build_card_html(data):
    from datetime import datetime
    now  = datetime.now().strftime("%A, %d %B %Y · %I:%M %p")
    rc   = _rain_color(data["rain_prob"])
    try:
        prob = int(data["rain_prob"].replace("%", ""))
    except Exception:
        prob = 0
    icon = "🌧️" if prob > 60 else ("🌦️" if prob > 30 else "☀️")

    dot_colors = ["#6366f1","#7c3aed","#db2777","#d97706","#059669"]
    ev_rows = ""
    for i, ev in enumerate(data["events"]):
        dc = dot_colors[i % len(dot_colors)]
        ev_rows += (
            f'<div class="ev-row">'+
            f'<span class="ev-dot" style="background:{dc}"></span>'+
            f'<span class="ev-time">{ev["time"]}</span>'+
            f'<span class="ev-title">{ev["title"]}</span>'+
            f'</div>'
        )

    task_pills = "".join(
        f'<span class="task-pill">{t}</span>' for t in data["tasks"])
    rem_chips  = "".join(
        f'<div class="rem-chip">{r}</div>' for r in data["reminders"])

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Syne:wght@700;800&display=swap');
*{{box-sizing:border-box}}
.ac{{font-family:'Inter',sans-serif;max-width:720px;margin:24px auto;border-radius:20px;
    overflow:hidden;box-shadow:0 4px 6px rgba(0,0,0,.05),0 16px 40px rgba(0,0,0,.08);
    background:#ffffff;color:#1e293b;border:1px solid #e2e8f0}}
.ac-hd{{background:linear-gradient(135deg,#f8faff 0%,#eff2ff 50%,#f0f7ff 100%);
        padding:26px 32px 20px;border-bottom:1px solid #e0e7ff;position:relative;overflow:hidden}}
.ac-hd::before{{content:"";position:absolute;inset:0;
    background:radial-gradient(ellipse at 85% 10%,rgba(99,102,241,.08),transparent 60%)}}
.ac-hd-top{{display:flex;justify-content:space-between;align-items:flex-start;position:relative}}
.ac-ttl{{font-family:'Syne',sans-serif;font-size:21px;font-weight:800;
         color:#1e1b4b;letter-spacing:-.3px;margin:0}}
.ac-sub{{font-size:12px;color:#6366f1;margin-top:4px;font-weight:500}}
.ac-dt{{font-size:10.5px;color:#94a3b8;text-align:right;line-height:1.7}}
.ac-wx{{background:linear-gradient(90deg,#dbeafe,{rc}22);
        padding:15px 32px;display:flex;align-items:center;gap:18px;
        border-bottom:1px solid #e0e7ff}}
.ac-wx-ico{{font-size:36px;line-height:1}}
.ac-wx-tmp{{font-family:'Syne',sans-serif;font-size:32px;font-weight:800;color:#1e40af}}
.ac-wx-meta{{display:flex;flex-direction:column;gap:3px}}
.ac-wx-bdg{{font-size:11px;font-weight:600;padding:2px 10px;border-radius:20px;
            background:#dbeafe;color:#1d4ed8;display:inline-block;margin-bottom:2px;
            border:1px solid #bfdbfe}}
.ac-wx-det{{font-size:11px;color:#64748b}}
.ac-body{{padding:22px 32px;display:flex;flex-direction:column;gap:20px;background:#ffffff}}
.ac-lbl{{font-size:10px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;
         color:#6366f1;margin-bottom:10px;display:flex;align-items:center;gap:8px}}
.ac-lbl::after{{content:"";flex:1;height:1px;background:#e0e7ff}}
.ev-row{{display:flex;align-items:center;gap:12px;padding:9px 14px;border-radius:10px;
         background:#f8faff;margin-bottom:6px;border:1px solid #e0e7ff;
         transition:background .15s}}
.ev-dot{{width:8px;height:8px;border-radius:50%;flex-shrink:0}}
.ev-time{{font-size:11px;font-weight:600;color:#6366f1;min-width:72px;flex-shrink:0}}
.ev-title{{font-size:13px;color:#334155;font-weight:500}}
.tasks-wrap{{display:flex;flex-wrap:wrap;gap:7px}}
.task-pill{{font-size:11px;font-weight:500;padding:5px 13px;border-radius:20px;
            background:#eff6ff;color:#3730a3;border:1px solid #c7d2fe}}
.inspo{{border-left:3px solid #818cf8;padding:12px 16px;background:#f5f3ff;
        border-radius:0 10px 10px 0;font-size:13px;color:#4c1d95;
        font-style:italic;line-height:1.6}}
.rem-chip{{font-size:12px;padding:8px 13px;border-radius:10px;
           background:#fffbeb;color:#92400e;border:1px solid #fde68a;
           margin-bottom:6px;line-height:1.5}}
.ac-ft{{padding:13px 32px;background:#f8faff;
        border-top:1px solid #e0e7ff;
        display:flex;justify-content:space-between;align-items:center}}
.ac-ft-l{{font-size:10px;font-weight:600;letter-spacing:1px;
          color:#059669;text-transform:uppercase}}
.ac-ft-r{{font-size:10px;color:#94a3b8}}
</style>
<div class="ac">
  <div class="ac-hd">
    <div class="ac-hd-top">
      <div>
        <div class="ac-ttl">📋 Daily Briefing</div>
        <div class="ac-sub">Good morning — here's your day at a glance</div>
      </div>
      <div class="ac-dt">{now}</div>
    </div>
  </div>
  <div class="ac-wx">
    <div class="ac-wx-ico">{icon}</div>
    <div class="ac-wx-tmp">{data["temp"]}</div>
    <div class="ac-wx-meta">
      <span class="ac-wx-bdg">🌧 {data["rain_prob"]} rain chance</span>
      <span class="ac-wx-det">Expected: {data["rain_mm"]} · Chennai, Tamil Nadu</span>
    </div>
  </div>
  <div class="ac-body">
    <div>
      <div class="ac-lbl">📅 Calendar Events</div>
      {ev_rows or '<div class="ev-row"><span class="ev-title">No events found</span></div>'}
    </div>
    <div>
      <div class="ac-lbl">✅ Tasks</div>
      <div class="tasks-wrap">{task_pills or '<span class="task-pill">No tasks</span>'}</div>
    </div>
    <div>
      <div class="ac-lbl">💡 Daily Thought</div>
      <div class="inspo">{data["inspiration"] or "Stay focused and make today count."}</div>
    </div>
    <div>
      <div class="ac-lbl">🔔 Reminders</div>
      {rem_chips or '<div class="rem-chip">✅ No special reminders today.</div>'}
    </div>
  </div>
  <div class="ac-ft">
    <span class="ac-ft-l">⚡ Powered by ReAct Agent</span>
    <span class="ac-ft-r">Llama 3.3 70B · Groq · Open-Meteo</span>
  </div>
</div>"""

def _wrap_full_page(card_html: str) -> str:
    """
    Wrap the card HTML fragment in a complete, self-contained HTML page.
    Includes Google Fonts, a clean page background, and print-friendly CSS.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Daily Briefing</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Syne:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: #f1f5f9;
      min-height: 100vh;
      display: flex;
      justify-content: center;
      align-items: flex-start;
      padding: 40px 16px;
      font-family: 'Inter', sans-serif;
    }}
    @media print {{
      body {{ background: #fff; padding: 0; }}
      .ac {{ box-shadow: none !important; border: 1px solid #e2e8f0 !important; }}
    }}
  </style>
</head>
<body>
  {card_html}
</body>
</html>"""


def _download_card(card_html: str) -> None:
    """
    Write the full HTML page to /tmp/daily_briefing.html and trigger
    an automatic browser download via google.colab.files.
    Falls back to saving in the current directory outside Colab.
    """
    from datetime import datetime
    filename  = f"daily_briefing_{datetime.now().strftime('%Y%m%d')}.html"
    full_page = _wrap_full_page(card_html)

    try:
        # ── Colab: write to /tmp then trigger download dialog ──
        tmp_path = f"/tmp/{filename}"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(full_page)
        from google.colab import files          # type: ignore
        files.download(tmp_path)
        print(f"📥 Downloaded: {filename}")
    except ImportError:
        # ── Outside Colab: save to current working directory ───
        import os
        out_path = os.path.join(os.getcwd(), filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(full_page)
        print(f"💾 Saved to: {out_path}")
    except Exception as ex:
        print(f"⚠️  Download error: {ex}")


def render_adaptive_card(final_answer: str) -> None:
    """
    1. Parse the JSON block from the agent's Final Answer.
    2. Build the card HTML.
    3. Render it inline in the Colab output cell.
    4. Auto-download it as a self-contained HTML file.
    """
    try:
        from IPython.display import display, HTML
        data     = _parse_briefing(final_answer)
        card_html = _build_card_html(data)
        # ── Inline render ──────────────────────────────────────
        display(HTML(card_html))
        # ── Auto-download ──────────────────────────────────────
        _download_card(card_html)
    except ImportError:
        print("⚠️  IPython not available — skipping card render.")
    except Exception as ex:
        print(f"⚠️  Card render error: {ex}")


# ── 9. MAIN ──────────────────────────────────────────────────
def main():
    # ── Groq API Key via Colab Secrets (zero exposure) ────────
    # One-time setup:
    #   Colab sidebar → 🔑 Secrets → + Add new secret
    #   Name: GROQ_API_KEY  |  Value: gsk_...  |  Toggle Notebook access ON
    # Free key at: https://console.groq.com → API Keys
    try:
        from google.colab import userdata
        groq_api_key = userdata.get("GROQ_API_KEY").strip()
        pass  # silent
    except Exception as e:
        raise RuntimeError(
            "\n🔑 GROQ_API_KEY not found in Colab Secrets.\n"
            "  1. Get free key: https://console.groq.com → API Keys\n"
            "  2. Colab sidebar → 🔑 Secrets → + Add new secret\n"
            "     Name: GROQ_API_KEY | Value: gsk_... | Toggle Notebook access ON\n"
        ) from e

    client = Groq(api_key=groq_api_key)

    USER_QUERY = textwrap.dedent("""
        Good morning! Please prepare my complete daily briefing for today.
        I need:
        1. Current weather conditions in Chennai and rain forecast.
        2. My calendar events and task list for today.
        3. A motivational thought to start the day.
        4. Smart commute and day reminders based on the weather and my schedule.
        Compile everything into a single, well-formatted morning briefing.
    """).strip()

    final_answer = run_react_agent(USER_QUERY, client)

    # Adaptive card
    render_adaptive_card(final_answer)


if __name__ == "__main__":
    main()
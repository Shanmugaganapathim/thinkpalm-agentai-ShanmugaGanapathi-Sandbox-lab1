# thinkpalm-agentai-ShanmugaGanapathi-Sandbox-lab1

M. Shanmuga Ganapathi
Tech lead

Sandbox Lab 1

Discription:

1. ReAct Pattern — The agent reasons step-by-step (Thought → Action → Observation) across 4 tools before producing a final answer.

2. Zero Cost & Zero Key Exposure — Runs on Groq's free tier (Llama 3.3 70B) with the API key stored in Colab Secrets — never visible in the notebook, safe to share

3. Fetches real Chennai weather (Open-Meteo), reads your Google Drive planner, pulls a motivational quote (AdviceSlip) via live API calls — and generates smart commute reminders through a logic-based rule engine that analyses the collected data

4. Structured JSON Contract — The LLM is prompted to emit a typed JSON block in its final answer

5 Adaptive Card Output — Renders a light-themed HTML card inline in the Colab cell and auto-downloads it as a self-contained daily_briefing_YYYYMMDD.html file to your system

# thinkpalm-agentai-ShanmugaGanapathi-Sandbox-lab1

M. Shanmuga Ganapathi
Tech lead

Sandbox Lab 1

Discription:

1. Takes a User Query
The script captures user input through the main() function, specifically requesting the destination and the intended activity.
Location Input: location = input("Action Input: ").
Plan Input: user_query = input().

2. Calls a Tool
The weather_tool() function acts as the "Action" component.
Execution: It makes a live API call to Open-Meteo to retrieve temperature and rain data for a specific location.
Observation: The returned weather string is treated as the "observation" that the LLM must process.

3. Reasons Step-by-Step
The script enforces the "Reasoning" requirement via a strict System Prompt in the llm_reason() function.
Prompt Structure: It instructs the model to provide a Thought: block (reasoning) followed by a Final Answer: block.
Contextual Reasoning: The LLM evaluates the weather data against the user's specific plan before formulating advice.

4. Returns Final Answer
The format_response() and main() functions extract the concluding advice from the LLM’s output.
Extraction: The script splits the response at the "Final Answer:" tag to isolate the specific recommendation for the user.

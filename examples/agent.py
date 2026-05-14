from camel import CamelClient
from camel.agent import Agent
from camel.tools import Tool


def get_weather(location: str) -> str:
    return f"Weather in {location}: 72°F, sunny"

def mod_of(a:int, b:int):
    if a==0 or b==0:
        return "You cannot do that!"
    return a%b

weather_tool = Tool(
    name="get_weather",
    description="Gets the current weather conditions for any city or location. Use this whenever the user asks about weather, temperature, or climate conditions.",
    schema={
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "The city or location name"}
        },
        "required": ["location"],
    },
    function=get_weather,
)

mod_tool = Tool(
    name="mod_of",
    description="Gives mod of two numbers!",
    schema={
        "type": "object",
        "properties": {
            "a": {"type": "int", "description": "first value"},
            "b": {"type": "int", "description": "second value"}
        },
        "required": ["a","b"],
    },
    function=mod_of,
)

client = CamelClient(model="gemma3:1b")
agent = Agent(client, tools=[weather_tool,mod_tool])

print("Running agent...")
result = agent.run(input("What is your question?: "))
print(f"Result: {result}")

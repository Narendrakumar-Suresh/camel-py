import json
from camel.tools import Tool

class Agent:
    def __init__(self, client, tools: list[Tool]):
        self.client = client
        self.tools = {t.name: t for t in tools}
        self.user_model = client.model

    def _create_tool_prompt(self) -> str:
        prompt = "You have access to the following tools:\n"
        for tool in self.tools.values():
            prompt += f"- {tool.name}: {tool.description}. Arguments: {tool.schema}\n"
        prompt += "\nTo use a tool, reply ONLY with a JSON object in this exact format: {\"tool\": \"tool_name\", \"arguments\": {\"arg1\": \"value\"}}. Do not add any other text."
        prompt += "If you do not need a tool, reply normally with plain text."
        return prompt

    def run(self, prompt: str):
        system_prompt = self._create_tool_prompt()
        full_prompt = f"{system_prompt}\n\nUser: {prompt}"

        response = self.client.chat(full_prompt)
        output = response.text.strip()
        
        start_idx = output.find('{')
        end_idx = output.rfind('}')

        if start_idx != -1 and end_idx != -1:
            json_str = output[start_idx:end_idx+1]
            try:
                tool_call = json.loads(json_str)
                tool_name = tool_call.get("tool")
                args = tool_call.get("arguments", {})

                if tool_name and tool_name in self.tools:
                    try:
                        result = self.tools[tool_name].run(args)
                    except Exception as e:
                        return self.client.chat(f"{prompt}\n\nError using tool: {e}").text

                    final_prompt = f"{prompt}\n\nTool '{tool_name}' returned: {result}\n\nProvide a natural language response based on this information."

                    return self.client.chat(final_prompt).text

            except json.JSONDecodeError:
                pass
        
        return output

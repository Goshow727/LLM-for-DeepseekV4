import json
import os
from openai import OpenAI
from tools import TOOL_SCHEMAS, TOOL_HANDLERS


def chat(history: list) -> str:
    client = OpenAI(
        api_key=os.environ["DEEPSEEK_API_KEY"],
        base_url="https://api.deepseek.com/v1",
    )
    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
    working_history = list(history)

    while True:
        response = client.chat.completions.create(
            model=model,
            messages=working_history,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
        )
        message = response.choices[0].message

        if not message.tool_calls:
            return message.content

        working_history.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in message.tool_calls
            ],
        })

        for tc in message.tool_calls:
            args = json.loads(tc.function.arguments)
            try:
                result = TOOL_HANDLERS[tc.function.name](args)
            except Exception as e:
                result = f"Error executing {tc.function.name}: {e}"

            working_history.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

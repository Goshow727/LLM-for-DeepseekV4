import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
from dotenv import load_dotenv
from openai import APIError
from memory import Memory
from multimodal import prepare_image
import client


def parse_user_input(text: str) -> tuple[str | None, str]:
    if text.startswith("image:"):
        rest = text[len("image:"):]
        parts = rest.split(" ", 1)
        image_source = parts[0].strip()
        if not image_source:
            return None, text
        message_text = parts[1] if len(parts) == 2 else ""
        return image_source, message_text
    return None, text


def build_content(image_source: str | None, text: str):
    if image_source is None:
        return text
    image_part = prepare_image(image_source)
    return [{"type": "text", "text": text}, image_part]


def main():
    load_dotenv()
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("Error: DEEPSEEK_API_KEY is not set.")
        print("Create a .env file with: DEEPSEEK_API_KEY=your_key_here")
        sys.exit(1)

    memory = Memory()
    print("DeepSeek CLI — type 'exit' to quit.")
    print("To include an image: image:<path_or_url> Your message here\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not user_input:
            continue

        image_source, text = parse_user_input(user_input)

        try:
            content = build_content(image_source, text)
        except ValueError as e:
            print(f"Image error: {e}\n")
            continue

        memory.add_message("user", content)

        try:
            reply = client.chat(memory.get_history())
        except APIError as e:
            print(f"API error: {e}\n")
            memory.get_history().pop()
            continue

        memory.add_message("assistant", reply)
        print(f"Assistant: {reply}\n")


if __name__ == "__main__":
    main()

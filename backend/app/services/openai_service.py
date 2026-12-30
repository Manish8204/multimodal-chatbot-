import os
from openai import AsyncOpenAI

def format_turn(role, text, image=None):
    if not image:
        return {"role":role, "content":text}
    return {"role":role, "content":[{"type":"text", "text":text},
                                     {"type":"image_url", "image_url":{"url":image}}]}

async def process_message(message, image_url=None, history=()):
    key = os.environ.get("OPENAI_API_KEY","").strip()
    if not key or key in ("your_key_here","your_api_key_here"):
        return f"[Offline demo] Received {len(message)} characters and {int(bool(image_url))} image. Previous turns: {len(history)//2}. No AI call was made."
    turns=[format_turn(*m) for m in history]
    turns.append(format_turn("user",message,image_url))
    async with AsyncOpenAI(api_key=key, timeout=45, max_retries=1) as client:
        response = await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),
            messages=turns, max_completion_tokens=1024)
    content = response.choices[0].message.content
    if not content:
        raise ValueError("Missing assistant reply")
    return content

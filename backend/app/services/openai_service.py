import os
from openai import AsyncOpenAI

def format_turn(role, text, image=None):
    if not image:
        return {"role":role, "content":text}
    return {"role":role, "content":[{"type":"text", "text":text},
                                     {"type":"image_url", "image_url":{"url":image}}]}

def inspect_image(data_url):
    import base64
    from io import BytesIO
    from PIL import Image, ImageOps, ImageStat
    raw=base64.b64decode(data_url.split(",",1)[1],validate=True)
    with Image.open(BytesIO(raw),formats=["PNG","JPEG","WEBP"]) as im:
        if im.width*im.height>16000000:
            raise ValueError("Use a smaller image")
        normal=ImageOps.exif_transpose(im)
        w,h=normal.size
        thumb=normal.convert("RGB")
        thumb.thumbnail((128,128))
        rgb=tuple(round(v) for v in ImageStat.Stat(thumb).mean)
        brightness=round(ImageStat.Stat(thumb.convert("L")).mean[0]*100/255)
    return f"{w} × {h} pixels. Average color #{'%02x%02x%02x'%rgb}. Brightness {brightness}%."

def offline_reply(message,image_url,history):
    prefix="[Offline demo] "
    previous=next((text for role,text,_ in reversed(history) if role=="user"),None)
    if image_url:
        try:
            return prefix+inspect_image(image_url)+" Measured locally. Image captioning requires a configured vision model."
        except Exception:
            return prefix+"I couldn't decode the image. Use a JPEG, PNG or WebP up to 16 megapixels."
    if previous and any(word in message.lower() for word in ("previous", "last message", "earlier")):
        return prefix+"Your previous message was " + previous[:450]
    if any(word in message.lower() for word in ("count","words","characters")):
        return prefix+f"Your message contains {len(message.split())} words and {len(message)} characters."
    return prefix+"Upload a picture to measure its size, color and brightness, ask for your previous message or count the words in a message. Open-ended chat requires a configured model."

async def process_message(message, image_url=None, history=()):
    key = os.environ.get("OPENAI_API_KEY","").strip()
    if not key or key in ("your_key_here","your_api_key_here"):
        return offline_reply(message,image_url,history)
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

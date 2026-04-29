import os
import json
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from google import genai
from google.genai import types
from groq import Groq

load_dotenv()

# --------------------
# Clients
# --------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

gemini_client = genai.Client(api_key=GEMINI_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)


# --------------------
# Schema
# --------------------
class Translated(BaseModel):
    bn: str = Field(description="Bangla translation")
    en: str = Field(description="English translation")
    ar: str = Field(description="Arabic translation")
    cn: str = Field(description="Chinese translation")
    hi: str = Field(description="Hindi translation")
    es: str = Field(description="Spanish translation")
    fr: str = Field(description="French translation")
    de: str = Field(description="German translation")
    it: str = Field(description="Italian translation")
    pt: str = Field(description="Portuguese translation")
    ru: str = Field(description="Russian translation")
    ja: str = Field(description="Japanese translation")
    ko: str = Field(description="Korean translation")
    ur: str = Field(description="Urdu translation")


# --------------------
# Safe fallback builder
# --------------------
def fallback_translation(text: str) -> Translated:
    return Translated(
        bn=text,
        en=text,
        ar=text,
        cn=text,
        hi=text,
        es=text,
        fr=text,
        de=text,
        it=text,
        pt=text,
        ru=text,
        ja=text,
        ko=text,
        ur=text,
    )


# --------------------
# Gemini
# --------------------
def translate_with_gemini(text: str) -> Translated:
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
Translate into:
Bangla, English, Arabic, Chinese, Hindi, Spanish, French, German,
Italian, Portuguese, Russian, Japanese, Korean, Urdu.

Return ONLY JSON.

Text: {text}
""",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Translated,
            temperature=0.2,
        ),
    )

    return response.parsed


# --------------------
# Groq fallback
# --------------------
def translate_with_groq(text: str) -> Translated:
    prompt = f"""
Return ONLY valid JSON:

{{
  "bn": "",
  "en": "",
  "ar": "",
  "cn": "",
  "hi": "",
  "es": "",
  "fr": "",
  "de": "",
  "it": "",
  "pt": "",
  "ru": "",
  "ja": "",
  "ko": "",
  "ur": ""
}}

Text: {text}
"""

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": "Return only JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content

    json_str = content[content.find("{") : content.rfind("}") + 1]
    data = json.loads(json_str)

    return Translated(**data)


# --------------------
# Main pipeline (Gemini → Groq → fallback)
# --------------------
def translate_text(text: str) -> Translated:
    # Step 1: Gemini
    try:
        return translate_with_gemini(text)
    except Exception as e1:
        print("⚠️ Gemini failed:", str(e1))

    # Step 2: Groq
    try:
        return translate_with_groq(text)
    except Exception as e2:
        print("⚠️ Groq failed:", str(e2))

    # Step 3: Final fallback (no API dependency)
    print("⚠️ Both models failed. Using fallback original text.")
    return fallback_translation(text)


# --------------------
# Test
# --------------------
if __name__ == "__main__":
    result = translate_text("আরিফ, কেমন আছ?")

    print("Bangla:", result.bn)
    print("English:", result.en)
    print("Arabic:", result.ar)
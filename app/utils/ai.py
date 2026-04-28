from google import genai
import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google.genai import types
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)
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
    
def translate_text(text: str) -> Translated:
    response = client.models.generate_content(
        # model="gemini-3-flash-preview",
        model="gemini-2.5-flash",
        contents=f"You are a translation expert. Translate the following text into Bangla, English, Arabic, Chinese, Hindi, Spanish, French, German, Italian, Portuguese, Russian, Japanese, Korean, and Urdu.\nText : {text}\n",
        config=types.GenerateContentConfig(
            response_mime_type= "application/json",
        response_schema= Translated,
        temperature= 0.2,
    )
)
    return response.parsed

if __name__ == "__main__":
   texts = translate_text("আরিফ, কেমন আছ?")
   print( "Bangla: ", texts.bn)
   print( "English: ", texts.en)
   print( "Arabic: ", texts.ar)

   
   
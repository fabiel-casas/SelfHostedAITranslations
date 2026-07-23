from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import httpx
import re
import os

app = FastAPI(title="Self-Hosted Translation API")

from typing import Optional, Dict
import json

class TranslationRequest(BaseModel):
    source_string: str = Field(..., description="The original text to translate.", json_schema_extra={"example": "Welcome back, <b>%1$s</b>!"})
    context_description: str = Field(..., description="Context to help the LLM understand how the string is used (e.g., 'Button label', 'Error message').", json_schema_extra={"example": "A greeting on a homepage"})
    target_languages: str = Field(..., description="Comma-separated ISO 639-1/3166-1 language codes to translate into.", json_schema_extra={"example": "es-ES, nl-NL"})
    platform: Optional[str] = Field(None, description="The target platform (e.g. 'Android', 'iOS'). Used to preserve platform-specific HTML tags and formatting tokens.", json_schema_extra={"example": "Android"})

class TranslationResponse(BaseModel):
    translations: Dict[str, str] = Field(..., description="A dictionary mapping the requested ISO language codes to their translated strings.", json_schema_extra={"example": {"es-ES": "¡Bienvenido de nuevo, <b>%1$s</b>!", "nl-NL": "Welkom terug, <b>%1$s</b>!"}})

OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://127.0.0.1:11434/api/generate")
MODEL_NAME = os.getenv("MODEL_NAME", "gemma4")

@app.post("/api/v1/translate", response_model=TranslationResponse, summary="Translate text into multiple languages")
async def translate(request: TranslationRequest):
    """
    Translate a source string into one or multiple target languages using a self-hosted LLM (Ollama).
    
    If the `platform` field is provided (e.g., 'Android'), the LLM will be strictly instructed to 
    preserve HTML tags and formatting tokens native to that platform.
    """
    system_prompt = (
        "You are a highly accurate UI translator. "
        "Your task is to translate the source text into the requested target languages. "
        "You must output a strict JSON object where the keys are the requested ISO 639-1/3166-1 language codes, and the values are the translated strings. "
        "Do not include any other text, markdown blocks, explanations, or conversational text."
    )
    
    if request.platform:
        system_prompt += (
            f" The target platform is {request.platform}. "
            f"CRITICAL: You must preserve any platform-specific string formatting tokens and HTML tags exactly as they appear in the source text. "
            f"Do not add any style attributes, inline CSS, or modify the HTML tags in any way.\n"
            f"Example (for Android):\n"
            f"Source Text: Hola Este es un texto de <b>prueba</b> %1$s\n"
            f"Target Languages: nl-NL, en-US\n"
            f'Correct Translation: {{"nl-NL": "Hallo Dit is een <b>voorbeeldtekst</b> van %1$s", "en-US": "Hello This is a <b>test</b> text from %1$s"}}\n'
            f'Incorrect Translation (DO NOT DO THIS): {{"nl-NL": "Hallo Dit is een <b style=\\"color:#FF0000;\\">test</b> %1$s"}}'
        )

    prompt = f"Context: {request.context_description}\nTarget Languages: {request.target_languages}\nSource Text: {request.source_string}"

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "format": "json"
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(OLLAMA_API_URL, json=payload, timeout=60.0)
            response.raise_for_status()
        except httpx.RequestError as e:
            raise HTTPException(status_code=500, detail=f"Error communicating with local LLM: {str(e)}")
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=500, detail=f"LLM API returned an error: {e.response.text}")

    data = response.json()
    generated_text = data.get("response", "")
    
    try:
        translations_dict = json.loads(generated_text)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="LLM did not return valid JSON")

    return TranslationResponse(translations=translations_dict)

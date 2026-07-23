# Self-Hosted LLM Translation API

This project provides a Python-based REST API that acts as a translation backend, powered by a self-hosted Large Language Model via [Ollama](https://ollama.com/). It uses FastAPI for high performance and includes support for preserving platform-specific formatting (like Android string formats and HTML tags).

## Prerequisites

- **Python 3.8+**
- **Ollama**: You must have Ollama installed and running on your local machine.

## Setup Instructions

### 1. Download the LLM Model
Ensure the `gemma` model is downloaded in your local Ollama instance:
```bash
ollama pull gemma
```
*Note: Make sure the Ollama application is running in the background before proceeding.*

### 2. Set Up the Virtual Environment
Navigate to the root of the project directory and create a virtual environment to manage dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install the required Python packages (`fastapi`, `uvicorn`, `pydantic`, `httpx`):
```bash
pip install -r requirements.txt
```

## Running the API

With the virtual environment activated and Ollama running locally, start the FastAPI server:
```bash
uvicorn main:app --reload
```
The server will start on `http://127.0.0.1:8000`.

## Testing the API

You can test the API by navigating to the interactive Swagger UI documentation at `http://127.0.0.1:8000/docs`, or by using `curl`.

### Example `curl` Request

The API exposes a `POST /api/v1/translate` endpoint. It accepts a JSON payload where you specify the source text, a description of the context, the target language, and optionally a platform (like "Android" or "iOS") to preserve string formatting tokens.

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/translate" \
     -H "Content-Type: application/json" \
     -d '{
       "source_string": "Welcome back, <b>%1$s</b>!",
       "context_description": "A greeting on a homepage",
       "target_languages": "es-ES, nl-NL",
       "platform": "Android"
     }'
```

### Expected Output
The model will return a clean JSON response containing a dictionary mapping the ISO codes to the translated text, preserving the `<b>` and `%1$s` tokens:
```json
{
  "translations": {
    "es-ES": "¡Bienvenido de nuevo, <b>%1$s</b>!",
    "nl-NL": "Welkom terug, <b>%1$s</b>!"
  }
}
```

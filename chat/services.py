"""Services for AI response generation."""

import logging
import os

import httpx
from google import genai
from google.genai import errors, types


logger = logging.getLogger(__name__)


def generate_ai_response(messages):
    """Generate an AI response using conversation history."""

    try:
        client = genai.Client(
            api_key=os.environ["GEMINI_API_KEY"]
        )

        contents = []

        for message in messages:
            role = "model" if message.role == "assistant" else "user"

            contents.append(
                types.Content(
                    role=role,
                    parts=[
                        types.Part.from_text(text=message.content)
                    ],
                )
            )

        response = client.models.generate_content(
           model="gemini-3.5-flash-lite",
            contents=contents,
        )

        return response.text or None

    except (errors.APIError, httpx.RequestError, KeyError):
        logger.warning("Gemini response generation failed.")
        return None
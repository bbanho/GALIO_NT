import asyncio
import random
import os
import logging
from typing import AsyncGenerator
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")


class AIService:
    """
    Abstraction layer for AI providers.
    Implements the 'Cascading Model Strategy':
    - Router: Fast, cheap model (GPT-3.5/Haiku) to determine intent.
    - Worker: Stronger model (GPT-4o/Sonnet/Opus) for actual generation.
    """

    @staticmethod
    async def determine_intent(prompt: str) -> str:
        """
        Uses a lightweight model to determine if the prompt is SIMPLE or COMPLEX.
        Falls back to heuristic if no API keys are present.
        """
        if OPENAI_API_KEY:
            try:
                client = AsyncOpenAI(api_key=OPENAI_API_KEY)
                response = await client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an intent classifier. Analyze the user prompt. If it requires code generation, refactoring, deep analysis, or has complex technical context, return 'COMPLEX'. If it is a simple question, greeting, or brief explanation, return 'SIMPLE'. Return ONLY the single word.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    max_tokens=10,
                    temperature=0,
                )
                intent = response.choices[0].message.content.strip().upper()
                return intent if intent in ["SIMPLE", "COMPLEX"] else "COMPLEX"
            except Exception as e:
                logging.exception(f"[AIService] OpenAI Intent Error: {e}")
        await asyncio.sleep(0.5)
        if (
            "complex" in prompt.lower()
            or "refactor" in prompt.lower()
            or "generate" in prompt.lower()
            or ("code" in prompt.lower())
            or ("fix" in prompt.lower())
        ):
            return "COMPLEX"
        return "SIMPLE"

    @staticmethod
    async def stream_response(
        prompt: str, model_tier: str, context: str, system_prompt: str
    ) -> AsyncGenerator[str, None]:
        """
        Streams response from the appropriate LLM based on tier.
        """
        full_prompt = f"CONTEXT FROM FILES:\n{context}\n\nUSER QUERY:\n{prompt}"
        if model_tier == "COMPLEX":
            if ANTHROPIC_API_KEY:
                try:
                    client = AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
                    async with client.messages.stream(
                        max_tokens=4096,
                        system=system_prompt,
                        messages=[{"role": "user", "content": full_prompt}],
                        model="claude-3-5-sonnet-20240620",
                    ) as stream:
                        async for text in stream.text_stream:
                            yield text
                    return
                except Exception as e:
                    logging.exception(f"[AIService] Anthropic Stream Error: {e}")
            if OPENAI_API_KEY:
                try:
                    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
                    stream = await client.chat.completions.create(
                        model="gpt-4o",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": full_prompt},
                        ],
                        stream=True,
                    )
                    async for chunk in stream:
                        if chunk.choices[0].delta.content is not None:
                            yield chunk.choices[0].delta.content
                    return
                except Exception as e:
                    logging.exception(f"[AIService] OpenAI GPT-4o Stream Error: {e}")
        if model_tier == "SIMPLE" and OPENAI_API_KEY:
            try:
                client = AsyncOpenAI(api_key=OPENAI_API_KEY)
                stream = await client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": full_prompt},
                    ],
                    stream=True,
                )
                async for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        yield chunk.choices[0].delta.content
                return
            except Exception as e:
                logging.exception(f"[AIService] OpenAI GPT-3.5 Stream Error: {e}")
        await asyncio.sleep(0.5)
        used_model = "Mock Model (No API Keys)"
        if OPENAI_API_KEY or ANTHROPIC_API_KEY:
            used_model = "Fallback Mock (API Error)"
        base_response = f"[{used_model}]\nIntent Detected: {model_tier}\nSystem Prompt: {system_prompt[:40]}...\n\nI received your request regarding '{prompt}'. Since I am running in fallback mode, I cannot generate live code, but I acknowledge the {len(context.splitlines())} lines of context provided."
        tokens = base_response.split(" ")
        for token in tokens:
            delay = random.uniform(0.02, 0.08)
            await asyncio.sleep(delay)
            yield (token + " ")
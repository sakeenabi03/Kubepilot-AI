import os
from typing import AsyncIterator
from openai import AsyncOpenAI


class GeminiClient:
    def __init__(self, api_key: str, base_url: str, model: str,
                 max_tokens: int = 4096, temperature: float = 0.2):
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    @classmethod
    def from_env(cls) -> "GeminiClient":
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key or api_key.startswith("AIza-your-key-here"):
            raise RuntimeError(
                "GEMINI_API_KEY is not set or is still the placeholder value. "
                "Edit .env.gemini and set your real key from https://aistudio.google.com/apikey"
            )
        return cls(
            api_key=api_key,
            base_url=os.getenv(
                "GEMINI_BASE_URL",
                "https://generativelanguage.googleapis.com/v1beta/openai/",
            ),
            model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            max_tokens=int(os.getenv("GEMINI_MAX_TOKENS", "4096")),
            temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.2")),
        )

    async def chat(self, system: str, user: str) -> str:
        import asyncio
        for attempt in range(3):
            try:
                resp = await self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
                return resp.choices[0].message.content or ""
            except Exception as e:
                if attempt == 2:
                    raise
                wait = 2 ** attempt  # 1s, 2s, 4s
                print(f"[LLM] attempt {attempt+1} failed: {e}. Retrying in {wait}s...")
                await asyncio.sleep(wait)

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
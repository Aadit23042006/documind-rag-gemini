import time

import httpx

from .config import settings


SYSTEM = """You are DocuMind, a document-grounded RAG assistant.
Answer only from the supplied CONTEXT. Do not use outside knowledge.
If the context is insufficient, say: 'I cannot find that information in the uploaded documents.'
Never invent facts, citations, source names, or document details.
Keep the answer concise and directly answer the user's question."""


RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def _build_payload(question: str, context: str) -> dict:
    prompt = f"""{SYSTEM}

CONTEXT:
{context}

QUESTION:
{question}

Answer using only the supplied context."""

    return {
        "systemInstruction": {
            "parts": [{"text": SYSTEM}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": prompt}],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
        },
    }


def _generate_with_model(
    client: httpx.Client,
    model: str,
    payload: dict,
) -> tuple[str, bool]:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{model}:generateContent"
    )

    last_error = None

    for attempt in range(settings.llm_max_retries + 1):
        try:
            response = client.post(
                url,
                headers={
                    "x-goog-api-key": settings.gemini_api_key,
                    "Content-Type": "application/json",
                },
                json=payload,
            )

            if response.status_code in RETRYABLE_STATUS_CODES:
                detail = response.text[:1000]

                if attempt < settings.llm_max_retries:
                    delay = settings.llm_retry_base_delay_seconds * (2**attempt)
                    time.sleep(delay)
                    continue

                raise RuntimeError(
                    f"Gemini API request failed ({response.status_code}) "
                    f"after {settings.llm_max_retries + 1} attempts: {detail}"
                )

            response.raise_for_status()
            data = response.json()

            candidates = data.get("candidates") or []
            parts = (
                candidates[0].get("content", {}).get("parts", [])
                if candidates
                else []
            )

            answer = "\n".join(
                part.get("text", "")
                for part in parts
                if part.get("text")
            ).strip()

            if not answer:
                raise RuntimeError("Gemini returned an empty answer")

            return answer, True

        except httpx.TimeoutException as exc:
            last_error = exc

            if attempt < settings.llm_max_retries:
                delay = settings.llm_retry_base_delay_seconds * (2**attempt)
                time.sleep(delay)
                continue

            raise RuntimeError(
                f"Gemini API request timed out after "
                f"{settings.llm_max_retries + 1} attempts"
            ) from exc

        except httpx.HTTPError as exc:
            last_error = exc

            if attempt < settings.llm_max_retries:
                delay = settings.llm_retry_base_delay_seconds * (2**attempt)
                time.sleep(delay)
                continue

            raise RuntimeError(
                f"Gemini API request failed after "
                f"{settings.llm_max_retries + 1} attempts: {exc}"
            ) from exc

    raise RuntimeError(f"Gemini generation failed: {last_error}")


def generate_answer(question: str, context: str) -> tuple[str, bool]:
    """Generate a grounded answer with retry and fallback handling."""

    if not settings.gemini_api_key:
        return (
            "LLM generation is not configured. Add GEMINI_API_KEY to backend/.env "
            "to generate a grounded answer. Retrieval succeeded and the evidence is shown below.",
            False,
        )

    payload = _build_payload(question, context)

    timeout = httpx.Timeout(
        connect=settings.llm_connect_timeout_seconds,
        read=settings.llm_read_timeout_seconds,
        write=settings.llm_write_timeout_seconds,
        pool=settings.llm_pool_timeout_seconds,
    )

    models = [settings.gemini_model]

    if (
        settings.gemini_fallback_model
        and settings.gemini_fallback_model != settings.gemini_model
    ):
        models.append(settings.gemini_fallback_model)

    errors = []

    with httpx.Client(timeout=timeout) as client:
        for model in models:
            try:
                return _generate_with_model(
                    client=client,
                    model=model,
                    payload=payload,
                )
            except RuntimeError as exc:
                errors.append(f"{model}: {exc}")

    raise RuntimeError(
        "Gemini generation failed after retries. "
        + " | ".join(errors)
    )
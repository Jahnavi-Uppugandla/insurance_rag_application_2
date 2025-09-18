import requests
import json
import logging
import os
from typing import Any


class OllamaService:
    def __init__(self):
        # Prefer OLLAMA_MODEL if set; fall back to MODEL_NAME for compatibility; default tinyllama
        self.model = os.getenv("OLLAMA_MODEL") or os.getenv("MODEL_NAME", "tinyllama")
        self.host = os.getenv("OLLAMA_HOST", "localhost")
        self.port = os.getenv("OLLAMA_PORT", "11434")
        # If OLLAMA_BASE_URL is provided, use it verbatim; else build from host/port
        self.base_url = os.getenv("OLLAMA_BASE_URL", f"http://{self.host}:{self.port}")

    def is_model_available(self) -> bool:
        """Check if the specified model is available in Ollama."""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if r.status_code != 200:
                return False
            models = r.json().get("models", [])
            # support both exact and prefix tags (e.g., "tinyllama:latest")
            return any(m.get("name", "").startswith(self.model) for m in models)
        except Exception as e:
            logging.error(f"Failed to check model availability: {e}")
            return False

    def pull_model(self) -> bool:
        """Attempt to pull the model if it's missing."""
        try:
            logging.info(f"Pulling model {self.model} ...")
            with requests.post(
                f"{self.base_url}/api/pull",
                json={"name": self.model},
                stream=True,
                timeout=600,
            ) as resp:
                if resp.status_code not in (200, 201):
                    logging.error(f"Pull failed status={resp.status_code} body={resp.text}")
                    return False
                for line in resp.iter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line.decode("utf-8"))
                        if data.get("status") == "success":
                            logging.info(f"Model {self.model} pulled successfully")
                            return True
                    except Exception:
                        # ignore non-JSON progress lines
                        pass
            return False
        except Exception as e:
            logging.error(f"Failed to pull model: {e}")
            return False

    def _build_prompt(self, prompt: str, context: str) -> str:
        """Build a conservative prompt. Skip RAG boilerplate if context is empty."""
        if context and context.strip():
            return (
                "You are an insurance RAG assistant.\n"
                "- Use the context only if it directly answers the question.\n"
                "- If the context is not relevant, reply exactly: "
                "\"I couldn't find relevant info in the uploaded documents.\"\n"
                "- Keep answers concise (1–4 sentences).\n\n"
                f"Question: {prompt}\n\n"
                f"Context:\n{context}\n"
            )
        # No context (or clearly irrelevant) → short, direct answer
        return f"Answer briefly (1–2 sentences): {prompt}"

    def generate_response(self, prompt: str, context: str = "") -> str:
        """Generate response using Ollama."""
        try:
            # Ensure model is present
            if not self.is_model_available():
                if not self.pull_model():
                    raise Exception(f"Model {self.model} not available and failed to pull")

            full_prompt = self._build_prompt(prompt, context)

            payload: dict[str, Any] = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    # keep options minimal and Ollama-compatible
                    "temperature": 0.2,
                    "top_p": 0.9,
                    "num_predict": 256,  # <-- valid for Ollama (replaces invalid max_tokens)
                },
            }

            resp = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60,
            )

            if resp.status_code == 200:
                data = resp.json()
                return data.get("response", "No response generated")
            else:
                # Log server message to ease debugging
                logging.error("Ollama error %s: %s", resp.status_code, resp.text)
                raise Exception(f"Ollama API error: {resp.status_code}")

        except Exception as e:
            logging.error(f"Failed to generate response: {e}")
            raise

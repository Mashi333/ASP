from __future__ import annotations

from typing import Optional


class LlamaLLM:
    def __init__(
        self,
        model_id: str,
        device: str = "auto",
        max_new_tokens: int = 256,
        temperature: float = 0.2,
    ):
        self.model_id = model_id
        self.device = device
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self._pipeline = None
        self._tokenizer = None

    def _load(self):
        if self._pipeline is not None:
            return
        from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

        tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        model = AutoModelForCausalLM.from_pretrained(self.model_id)
        self._pipeline = pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            device_map=self.device,
        )
        self._tokenizer = tokenizer

    def complete(self, prompt: str) -> str:
        self._load()
        from transformers import GenerationConfig

        prompt_len = len(self._tokenizer.encode(prompt))
        gen_config = GenerationConfig.from_model_config(self._pipeline.model.config)
        gen_config.max_length = prompt_len + self.max_new_tokens
        gen_config.temperature = self.temperature
        gen_config.do_sample = self.temperature > 0
        gen_config.pad_token_id = self._pipeline.tokenizer.eos_token_id

        outputs = self._pipeline(prompt, generation_config=gen_config)
        if not outputs:
            return ""
        text = outputs[0].get("generated_text", "")
        return text[len(prompt) :] if text.startswith(prompt) else text

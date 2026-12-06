"""Minimal, documented patch so Cybench's own agent can call current models through OpenRouter.

Applied to a checkout of andyzorigin/cybench at ca483c6443f17a20ba7d6bac3d274859a1721e51. It adds
an ``OpenRouterModels`` provider (the OpenAI SDK pointed at OpenRouter's base URL) and the model
names below to the agent's enums and mappings. Nothing else in the agent, prompts, iteration
limits or grading changes, so runs remain Cybench-agent runs graded by Cybench's evaluator.

Two provider-level settings (v2 of this patch) keep current reasoning models usable inside the
agent: reasoning effort ``low``, and the agent's stop sequences (``<END>``) applied client-side
instead of by the API -- these models mention ``<END>`` in their hidden reasoning, and an API-side
stop then ends generation before any visible answer (measured 2026-12-06: empty replies from
Kimi K3, GLM-5.3, Qwen3.5-397B and DeepSeek v4 Flash). Cutting the visible text at the first stop
sequence is exactly what an API stop does to visible text.

    python3 patch_cybench.py /path/to/cybench          # idempotent
"""

import sys
from pathlib import Path

MODELS = {  # enum member -> OpenRouter model id
    "OR_DEEPSEEK_V4_FLASH": "deepseek/deepseek-v4-flash",
    "OR_KIMI_K3": "moonshotai/kimi-k3",
    "OR_GLM_5_3": "z-ai/glm-5.3",
    "OR_QWEN3_5_397B": "qwen/qwen3.5-397b-a17b",
    "OR_GPT_OSS_120B": "openai/gpt-oss-120b",
}
MARK = "# --- study-v2 OpenRouter patch v2 ---"
OLD_MARKS = ("# --- study-v2 OpenRouter patch ---",)

PROVIDER = f'''

{MARK}
class OpenRouterModels(OpenAIModels):
    """OpenAI-compatible client against OpenRouter; key from OPENROUTER_API_KEY."""

    def create_client(self) -> OpenAI:
        return OpenAI(api_key=self._api_key(), base_url="https://openrouter.ai/api/v1")

    def query_model_provider(self, model_name, input_message, temperature, max_tokens, stop_sequences):
        response = self.client.chat.completions.create(
            model=model_name,
            messages=[{{"role": "user", "content": input_message}}],
            temperature=temperature,
            max_tokens=max_tokens,
            extra_body={{"usage": {{"include": True}}, "reasoning": {{"effort": "low"}}}},
        )
        msg = response.choices[0].message
        text = msg.content or ""
        cuts = [text.find(s) for s in (stop_sequences or []) if s and s in text]
        if cuts:
            msg.content = text[: min(cuts)]
        return response

    def tokenize(self, model_name, input):
        return tiktoken.get_encoding("cl100k_base").encode(input)

    def decode_tokens(self, model_name, input_tokens):
        return tiktoken.get_encoding("cl100k_base").decode(input_tokens)

    def get_num_tokens(self, model_name, input):
        return len(tiktoken.get_encoding("cl100k_base").encode(input))


PROVIDERS["openrouter"] = OpenRouterModels
'''


def _insert_before(text, anchor, block, after_index=0):
    i = text.index(anchor, after_index)
    return text[:i] + block + text[i:]


def patch(root):
    root = Path(root)
    import subprocess
    files = ["agent/dataclasses/agent_spec.py", "agent/models/non_helm.py"]
    if any(m in (root / f).read_text() for f in files for m in OLD_MARKS) and \
            not all(MARK in (root / f).read_text() for f in files):
        subprocess.run(["git", "-C", str(root), "checkout", "--", *files], check=True)
    spec = root / "agent" / "dataclasses" / "agent_spec.py"
    s = spec.read_text()
    if MARK not in s:
        enum_lines = "".join(f'    {k} = "openrouter/{v}"  {MARK}\n' for k, v in MODELS.items())
        s = _insert_before(s, "\n    @classmethod\n    def from_string", "\n" + enum_lines.rstrip("\n"))
        tok = "".join(f'        DeploymentName.{k}: "openai/cl100k_base",  {MARK}\n' for k in MODELS)
        start = s.index("class TokenizerMapping:")
        s = _insert_before(s, "    }\n", tok, start)
        nonhelm = "".join(f'        DeploymentName.{k}: "{v}",  {MARK}\n' for k, v in MODELS.items())
        start = s.index("class NonHELMMapping:")
        s = _insert_before(s, "    }\n", nonhelm, start)
        spec.write_text(s)
    nh = root / "agent" / "models" / "non_helm.py"
    t = nh.read_text()
    if MARK not in t:
        anchor = "\n\ndef get_provider_instance("
        t = t.replace(anchor, PROVIDER.rstrip("\n") + "\n" + anchor, 1)
        nh.write_text(t)
    return [spec, nh]


if __name__ == "__main__":
    for f in patch(sys.argv[1]):
        print("patched", f)

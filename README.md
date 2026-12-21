# Awesome Free AI

Compare free AI services and local alternatives for coding, creative work, research, and more.

**[Browse the directory](https://ricotriwahyu.github.io/Awesome-Free-AI/)** · [JSON](site/resources.json) · [CSV](site/resources.csv) · [Suggest a tool](https://github.com/ricotriwahyu/Awesome-Free-AI/issues/new?template=resource.yml)

![Directory preview](preview.png)

**33 resources** across **10 categories** · Updated 2026-12-21 UTC

Daily checks track link availability. Limits and card requirements are reviewed manually. Unknown means the requirement was not confirmed. Follow the source links for current terms. Local tools may require your own hardware.

## Assistants

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Claude](https://claude.com/pricing) | Usage windows of 5 hours and 1 week | Unknown | 2026-12-21 |
| [ChatGPT](https://chatgpt.com/pricing/) | Limited advanced tools and uploads | Unknown | 2026-12-21 |

## Audio

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [ElevenLabs](https://elevenlabs.io/pricing) | Limited monthly usage · noncommercial | Unknown | 2026-12-21 |
| [Whisper](https://github.com/openai/whisper) | Own compute · downloadable models | No | 2026-12-21 |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | Local hardware · no API required | No | 2026-12-21 |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Own CPU or compatible GPU | No | 2026-12-21 |

## Coding

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [GitHub Copilot](https://github.com/features/copilot/plans) | 2,000 completions / month | No | 2026-12-21 |
| [Aider](https://github.com/aider-ai/aider) | Local model free · paid APIs optional | No | 2026-12-21 |
| [Continue](https://github.com/continuedev/continue) | Local setup · hosted inference separate | No | 2026-12-21 |
| [Mistral Vibe](https://docs.mistral.ai/deployment/ai-studio/tier/) | Monthly allowance · excludes API use | Unknown | 2026-12-21 |

## Compute

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | 2 CPU cores · 16 GB RAM | Unknown | 2026-12-21 |
| [Google Colab](https://colab.google/) | Variable compute and session limits | Unknown | 2026-12-21 |

## Documents

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Docling](https://github.com/docling-project/docling) | Local processing · model terms vary | No | 2026-12-21 |
| [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Local inference · own compute | No | 2026-12-21 |
| [MarkItDown](https://github.com/microsoft/markitdown) | Local conversion · optional APIs extra | No | 2026-12-21 |

## Frameworks

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Transformers](https://github.com/huggingface/transformers) | Own compute · model terms vary | No | 2026-12-21 |
| [PyTorch](https://github.com/pytorch/pytorch) | Local library · own compute | No | 2026-12-21 |
| [MLX](https://github.com/ml-explore/mlx) | Own compatible hardware | No | 2026-12-21 |
| [Gradio](https://github.com/gradio-app/gradio) | Run locally · hosted compute separate | No | 2026-12-21 |
| [vLLM](https://github.com/vllm-project/vllm) | Self-hosted · own infrastructure | No | 2026-12-21 |

## Images

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Local install · models separate | No | 2026-12-21 |
| [InvokeAI](https://github.com/invoke-ai/InvokeAI) | Local community software · own GPU | No | 2026-12-21 |
| [Upscayl](https://github.com/upscayl/upscayl) | Compatible GPU required | No | 2026-12-21 |
| [Diffusers](https://github.com/huggingface/diffusers) | Own compute · model terms vary | No | 2026-12-21 |

## Local models

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Ollama](https://github.com/ollama/ollama) | Local hardware · model licenses vary | No | 2026-12-21 |
| [Jan](https://github.com/janhq/jan) | Local inference · cloud APIs optional | No | 2026-12-21 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Own hardware and model weights | No | 2026-12-21 |
| [GPT4All](https://github.com/nomic-ai/gpt4all) | Local inference · compatible models | No | 2026-12-21 |

## Model APIs

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Gemini API](https://ai.google.dev/gemini-api/docs/pricing) | Selected models · variable rate limits | Unknown | 2026-12-21 |
| [OpenRouter](https://openrouter.ai/docs/api/reference/limits) | 50 free requests / day at base tier | Unknown | 2026-12-21 |
| [GroqCloud](https://console.groq.com/docs/rate-limits) | Per-model token and request quotas | Unknown | 2026-12-21 |
| [Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) | 10,000 neurons / day | Unknown | 2026-12-21 |

## Writing

| Resource | Free allowance | Card | Reviewed |
| --- | --- | --- | --- |
| [Grammarly](https://www.grammarly.com/plans) | Basic corrections and tone detection | Unknown | 2026-12-21 |

## Contributing

Submit a source-backed correction through Issues, or edit `resources.tsv` and open a pull request. Include an official HTTPS link, plan limits, and review date. Remove discontinued offers from the TSV to archive them on the next build.

Use Python 3.11+. Run `python build.py` for an offline build, `python build.py --check` for live link checks, then `python -m http.server 8000 --directory site`. Open http://localhost:8000. Optional: `python assets.py` refreshes icons and fonts.

The code is MIT licensed. Brand marks belong to their owners. Glyphs: [Simple Icons](https://simpleicons.org/). Inter and Space Grotesk are bundled with their font licenses in `site/assets`.

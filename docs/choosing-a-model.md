# Choosing a model

The right model depends on your computer's memory. This guide helps you pick one that runs well, showing download sizes, RAM needs, licences, and speed considerations.

## Model table

| Name | Download size | Memory needed (RAM) | Licence |
|------|----------------|---------------------|---------|
| gemma4:e4b | 6.6 GB | about 9 GB | Apache 2.0 |
| gemma4:e2b | 4.6 GB | about 7 GB | Apache 2.0 |
| qwen3.5:9b | 6.6 GB | about 9 GB | Apache 2.0 |
| qwen3.5:4b | 3.3 GB | about 6 GB | Apache 2.0 |

The RAM figures are estimates: the download size plus two to three GB. The licence of each model is shown in the table.

## How to switch models

In the sidebar, find the **Ollama model** box and select your preferred model from the dropdown. Each model is installed with `ollama pull <name>`.

## Performance notes

Larger models are slower on a CPU. Longer meetings take several minutes on a CPU, so consider using a smaller model if you have limited RAM or are running on a laptop without a dedicated GPU.

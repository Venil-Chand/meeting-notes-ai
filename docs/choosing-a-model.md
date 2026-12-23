# Choosing a model

The right model depends on your computer's memory. This guide helps you pick one that runs well, with details on download size, RAM requirements, and licences.

## Model comparison

| Name | Download size | Memory needed | Licence |
|------|----------------|----------------|---------|
| gemma4:e4b | 9.6 GB | about 12 GB of free RAM | Apache 2.0 |
| qwen3.5:9b | 6.6 GB | about 9 GB of free RAM | Apache 2.0 |
| qwen3.5:4b | 3.3 GB | about 6 GB of free RAM | Apache 2.0 |

The licence of each model is shown in the table. All models listed are under Apache 2.0.

## How to switch models

In the app's sidebar, find the **Ollama model** box. There you can select which model to use for processing your meeting transcript. Each model is installed with `ollama pull <name>`.

## Performance notes

The RAM figures in the table are estimates: the download size plus two to three GB. Larger models are slower on a CPU, and longer meetings take several minutes on a CPU. Choose a smaller model if you have limited RAM or are running on a CPU-only machine.

# 🔬 MCP Secret Wrapper Latency Experiment

A performance experiment that measures the latency overhead introduced by the [Astrix Security MCP Secret Wrapper](https://www.npmjs.com/package/@astrix-security/mcp-secret-wrapper) compared to using hardcoded credentials directly.

## 📋 Background

When integrating secrets management into MCP (Model Context Protocol) workflows, there is a natural trade-off between **security** and **performance**. This experiment quantifies that trade-off by comparing:

| Scenario | Description |
|---|---|
| **Baseline (Direct)** | A subprocess call with credentials passed as hardcoded environment variables |
| **MCP Wrapper** | The same call routed through the `@astrix-security/mcp-secret-wrapper` via `npx` |

Both scenarios execute a minimal Python command (`import os; pass`) to isolate the overhead introduced by the wrapper itself.

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** with `npx` available in your PATH
- **pip** (Python package manager)

### Installation

```bash
git clone https://github.com/GroteGehaktBal/mcp-secret-wrapper-latency-experiment.git
cd mcp-secret-wrapper-latency-experiment
pip install -r requirements.txt
```

### Run the Experiment

```bash
python experiment.py
```

The script will:
1. Run **5 rounds × 10 iterations** per method (50 total measurements each)
2. Print live progress with ASCII bar charts to the console
3. Generate **4 separate charts** in the `results/` directory
4. Print a summary statistics table to the console

## 📊 Output

The experiment generates four charts in the `results/` directory:

### 1. Latency per Iteration

A grouped bar chart showing every individual measurement across all rounds. Round boundaries are marked with dashed lines.

![Latency per Iteration](results/latency_per_iteration.png)

### 2. Latency Distribution

A box plot comparing the statistical distribution (median, quartiles, outliers) of both methods side by side.

![Latency Distribution](results/latency_distribution.png)

### 3. Mean Latency per Round

A line chart tracking the mean latency per round, with the overhead area shaded. This helps identify whether performance is stable over time or affected by warm-up / caching effects.

![Mean Latency per Round](results/latency_per_round.png)

### 4. Summary Statistics

A clean table with all descriptive statistics: mean, median, standard deviation, minimum, maximum, total overhead, and the slowdown factor.

![Summary Statistics](results/summary_table.png)

## ⚙️ Configuration

You can adjust the experiment parameters at the top of `experiment.py`:

```python
ITERATIONS = 10       # Measurements per method per round
ROUNDS = 5            # Number of repeated rounds
WRAPPER_PACKAGE = "@astrix-security/mcp-secret-wrapper@0.0.2"
OUTPUT_DIR = "results"
```

## 🔍 Methodology

- **Timer**: Uses `time.perf_counter()` for high-resolution timing
- **Isolation**: Each measurement is an independent subprocess call
- **Interleaving**: Within each round, direct and wrapper calls alternate per iteration to reduce temporal bias
- **Warm-up**: The first round may show higher wrapper latency due to `npx` package caching; subsequent rounds reflect cached performance
- **Environment**: Results may vary based on system load, Node.js version, and network conditions

## 📁 Project Structure

```
.
├── experiment.py          # Main experiment script
├── requirements.txt       # Python dependencies
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── results/               # Generated charts (after running)
    ├── latency_per_iteration.png
    ├── latency_distribution.png
    ├── latency_per_round.png
    └── summary_table.png
```

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

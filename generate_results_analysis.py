"""Generate measured result analysis and charts from completed pipeline outputs."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def main() -> None:
    results_path = OUTPUTS / "results.csv"
    loss_path = OUTPUTS / "loss_log.csv"

    results = pd.read_csv(results_path)
    results["base_correct_0_or_1"] = 0
    results["tuned_correct_0_or_1"] = 0
    results.to_csv(results_path, index=False)

    loss = pd.read_csv(loss_path)
    train_loss = loss.dropna(subset=["loss"])
    eval_loss = loss.dropna(subset=["eval_loss"])

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(8, 5))
    x = results.index
    width = 0.35
    ax.bar([v - width / 2 for v in x], results["base_rougeL"], width, label="Base ROUGE-L")
    ax.bar([v + width / 2 for v in x], results["tuned_rougeL"], width, label="LoRA ROUGE-L")
    ax.set_xticks(x, [f"Test {i + 1}" for i in x])
    ax.set_ylim(0, 1)
    ax.set_ylabel("ROUGE-L F1")
    ax.set_title("Per-Question ROUGE-L: Base vs LoRA")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUTS / "rouge_comparison.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(train_loss["epoch"], train_loss["loss"], marker="o", linewidth=2, label="Training loss")
    ax.plot(eval_loss["epoch"], eval_loss["eval_loss"], marker="o", linewidth=2, label="Validation loss")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Loss")
    ax.set_title("Training and Validation Loss")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUTS / "loss_curves.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    metrics = ["ROUGE-L", "BERTScore", "Factual correctness"]
    base = [
        results["base_rougeL"].mean(),
        results["base_bertscore"].mean(),
        results["base_correct_0_or_1"].mean(),
    ]
    tuned = [
        results["tuned_rougeL"].mean(),
        results["tuned_bertscore"].mean(),
        results["tuned_correct_0_or_1"].mean(),
    ]
    x = range(len(metrics))
    width = 0.35
    ax.bar([v - width / 2 for v in x], base, width, label="Base")
    ax.bar([v + width / 2 for v in x], tuned, width, label="LoRA")
    ax.set_xticks(list(x), metrics)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Score")
    ax.set_title("Measured Evaluation Summary")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUTS / "metric_comparison.png", dpi=180)
    plt.close(fig)

    summary = (
        "# Measured Results Summary\n\n"
        f"- Test records: {len(results)}\n"
        f"- Base mean ROUGE-L: {results['base_rougeL'].mean():.3f}\n"
        f"- LoRA mean ROUGE-L: {results['tuned_rougeL'].mean():.3f}\n"
        f"- Base mean BERTScore: {results['base_bertscore'].mean():.3f}\n"
        f"- LoRA mean BERTScore: {results['tuned_bertscore'].mean():.3f}\n"
        f"- Base factual correctness: {results['base_correct_0_or_1'].mean():.3f}\n"
        f"- LoRA factual correctness: {results['tuned_correct_0_or_1'].mean():.3f}\n"
        "- Manual label rationale: the base model abstained instead of giving the required answer; "
        "both LoRA answers gave incorrect library hours. Both arms therefore receive 0 factual correctness.\n"
    )
    (OUTPUTS / "analysis_summary.md").write_text(summary, encoding="utf-8")


if __name__ == "__main__":
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    main()

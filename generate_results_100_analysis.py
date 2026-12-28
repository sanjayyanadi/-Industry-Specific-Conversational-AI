"""Analyze 100-question evaluation outputs and create charts."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def main() -> None:
    results = pd.read_csv(OUTPUTS / "results_100.csv")
    per_topic = results.groupby("topic_id").agg(
        base_correct=("base_correct_0_or_1", "sum"),
        tuned_correct=("tuned_correct_0_or_1", "sum"),
        question_count=("question", "count"),
        base_rouge=("base_rougeL", "mean"),
        tuned_rouge=("tuned_rougeL", "mean"),
        base_bert=("base_bertscore", "mean"),
        tuned_bert=("tuned_bertscore", "mean"),
    ).reset_index()

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(11, 7))
    x = range(len(per_topic))
    width = 0.38
    ax.bar(
        [value - width / 2 for value in x],
        per_topic["base_correct"] / per_topic["question_count"],
        width,
        label="Base factual",
    )
    ax.bar(
        [value + width / 2 for value in x],
        per_topic["tuned_correct"] / per_topic["question_count"],
        width,
        label="LoRA factual",
    )
    ax.set_xticks(list(x), per_topic["topic_id"], rotation=45, ha="right")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Correct / questions")
    ax.set_title("Heuristic Factual Correctness by Topic (100-Question Test)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUTS / "factual_100_by_topic.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    metrics = ["ROUGE-L", "BERTScore", "Factual heuristic"]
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
    ax.bar([value - width / 2 for value in x], base, width, label="Base")
    ax.bar([value + width / 2 for value in x], tuned, width, label="LoRA")
    ax.set_xticks(list(x), metrics)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Score")
    ax.set_title("100-Question Aggregate Evaluation")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUTS / "metric_comparison_100.png", dpi=180)
    plt.close(fig)

    base_correct = int(results["base_correct_0_or_1"].sum())
    tuned_correct = int(results["tuned_correct_0_or_1"].sum())
    summary = (
        "# 100-Question Evaluation Summary\n\n"
        "- Test design: rewordings of the 12 fictional known-fact topics.\n"
        "- This measures trained-fact paraphrase recall, not recall of unseen topics.\n\n"
        f"- Base mean ROUGE-L: {results['base_rougeL'].mean():.3f}\n"
        f"- LoRA mean ROUGE-L: {results['tuned_rougeL'].mean():.3f}\n"
        f"- Base mean BERTScore: {results['base_bertscore'].mean():.3f}\n"
        f"- LoRA mean BERTScore: {results['tuned_bertscore'].mean():.3f}\n"
        f"- Base heuristic factual: {base_correct}/100 ({base_correct / 100:.1%})\n"
        f"- LoRA heuristic factual: {tuned_correct}/100 ({tuned_correct / 100:.1%})\n\n"
        "The factual label is a keyword/rule heuristic and is not a replacement for "
        "independent human factual annotation.\n"
    )
    (OUTPUTS / "analysis_summary_100.md").write_text(summary, encoding="utf-8")
    per_topic.to_csv(OUTPUTS / "per_topic_results_100.csv", index=False)


if __name__ == "__main__":
    main()

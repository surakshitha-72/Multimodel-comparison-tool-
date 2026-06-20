from llm import ask, MODELS

QUESTION = "Explain the difference between supervised and unsupervised learning in two sentences."


def run_comparison(question: str) -> None:
    print(f"\nQuestion: {question}\n")
    print("=" * 72)

    results = [ask(question, model) for model in MODELS]

    # Column widths
    col = 17

    # Header row
    headers = [r["model"].split("/")[-1][:col] for r in results]
    print("  ".join(h.ljust(col) for h in headers))
    print("-" * (col * len(results) + 2 * (len(results) - 1)))

    # Answer preview (first 120 chars per model, wrapped into rows)
    previews = []
    for r in results:
        if r["error"]:
            text = f"ERROR: {r['error']}"
        else:
            text = r["answer"] or ""
        # Wrap into lines of col characters
        chunks = [text[i : i + col] for i in range(0, max(len(text), 1), col)]
        previews.append(chunks[:7])  # show up to 7 rows

    max_rows = max(len(p) for p in previews)
    for row in range(max_rows):
        line_parts = []
        for p in previews:
            cell = p[row] if row < len(p) else ""
            line_parts.append(cell.ljust(col))
        print("  ".join(line_parts))

    print("-" * (col * len(results) + 2 * (len(results) - 1)))

    # Metrics row
    for r in results:
        latency = f"{r['latency']:.2f}s" if r["latency"] is not None else "—"
        cost = f"${r['cost']:.5f}" if r["cost"] is not None else "—"
        tokens = f"{r['in_tokens']}→{r['out_tokens']} tok"
        print(f"  {r['model'].split('/')[-1][:col-2]}")
        print(f"    Latency : {latency}")
        print(f"    Tokens  : {tokens}")
        print(f"    Cost    : {cost}")
        print()


if __name__ == "__main__":
    import sys
    question = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else QUESTION
    run_comparison(question)

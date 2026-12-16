import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] / "data" / "policies"

STOP = set(
    "از به تا در را و یا که برای با من هر چند است باید چه چقدر روز هزینه سقف سالانه".split()
)


def words(text):
    text = text.translate(
        str.maketrans("يكآأ", "یکاا")
    )

    return {
        word.removesuffix("های").removesuffix("ها")
        for word in re.findall(r"[^\W\d_]+", text)
    } - STOP


def search_policies(query):
    terms = words(query)

    if not terms:
        return []

    hits = []

    for name in (
        "3_leave_policy",
        "4_mission_policy",
        "5_expense_policy",
    ):
        text = (ROOT / (name + ".md")).read_text(
            encoding="utf-8-sig"
        )

        text = re.sub(r"(?m)^\s*>.*$", "", text)

        blocks = re.split(
            r"(?m)^\*\*بند (\d+) · ",
            text,
        )

        clauses = list(zip(blocks[1::2], blocks[2::2]))

        if name == "3_leave_policy":
            clauses.append(
                ("intro", blocks[0].strip().split("\n")[-1])
            )

        for number, body in clauses:
            score = (
                2 * len(terms & words(body))
                + len(terms & words(body.split("**")[0]))
            )

            if score:
                hits.append(
                    (
                        score,
                        {
                            "source": name + ".md",
                            "clause": number,
                            "text": body.replace("**", "").strip(),
                        },
                    )
                )

    return [
        item
        for _, item in sorted(
            hits,
            key=lambda x: -x[0],
        )[:5]
    ]
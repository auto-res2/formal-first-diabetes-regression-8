"""スキーマ（claims.json、検証の結果を含む）から、論文（report/report.tex）を書き出す。

論文の文は、claims の説明の文（Lean の式が言っていることだけを書いたもの）と、検証の結果から作る。文を書き足さない。
使い方: python formal/write_report.py <スキーマを置いた commit>
"""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

FORMAL = Path(__file__).parent
REPORT = FORMAL.parent / "report"
REPOSITORY_URL = "https://github.com/auto-res2/formal-first-diabetes-regression-8"
AXIOM_KIND = {"airas": "公理（AIRAS の仕組み）", "read": "公理（artifact からの読み取り）"}

schema_text = (FORMAL / "claims.json").read_text(encoding="utf-8")
schema = json.loads(schema_text)
claims = {claim["id"]: claim for claim in schema["claims"]}
declarations = {declaration["id"]: declaration for declaration in schema["declarations"]}
values = {name: variable["verified"]["value"] for name, variable in schema["variables"].items()}
lines_of_schema = schema_text.splitlines()
unfinished = [claim["id"] for claim in schema["claims"] if claim["result"]["status"] not in ("verified", "axiom", "unverifiable")]
if unfinished:
    sys.exit(f"判定が付いていない claims があるので、論文に書けない: {unfinished}")


def tex(text: str) -> str:
    """文を LaTeX に直す。URL と、長い名前は、途中で折り返せるようにする。"""
    parts = []
    for piece in re.split(r"(https?://[^\s）、。]+|[0-9a-f]{40,}|[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+)", text):
        if re.fullmatch(r"https?://\S+", piece):
            parts.append(f"\\url{{{piece}}}")
        elif re.fullmatch(r"[0-9a-f]{40,}", piece):
            parts.append("\\texttt{" + "\\allowbreak{}".join(piece[n:n + 8] for n in range(0, len(piece), 8)) + "}")
        elif re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+", piece):
            parts.append(f"\\path{{{piece}}}")
        else:
            for old, new in [("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("#", "\\#"), ("_", "\\_"), ("~", "\\textasciitilde{}"),
                             ("<", "$<$"), ("≤", "$\\le$")]:
                piece = piece.replace(old, new)
            parts.append(piece)
    return "".join(parts)


def cid(identifier: str) -> str:
    line = next(n for n, text in enumerate(lines_of_schema, 1) if text.strip() == f'"id": "{identifier}",')
    return f"\\cid{{{identifier}}}{{{line}}}"


def sentences(explanation: str) -> tuple[str, list[str]]:
    lines = explanation.split("\n")
    return "".join(line for line in lines if not line.startswith("- ")), [line[2:] for line in lines if line.startswith("- ")]


def kinds(axioms: list[str]) -> str:
    """依存した公理を、種類ごとに並べる。"""
    groups = {}
    for axiom in axioms:
        if "._native." in axiom:  # native_decide が、定理ごとに置く公理
            groups.setdefault("Lean が実行した計算", []).append(axiom.split("_")[0])
            continue
        claim = claims[axiom.removesuffix("_axiom")]
        label = AXIOM_KIND.get(claim["axiom_kind"], "検証不能")
        groups.setdefault(label, []).append(claim["id"])
    return "、".join(f"{label} {'、'.join(identifiers)}" for label, identifiers in groups.items())


def verdict(claim: dict) -> str:
    result = claim["result"]
    if result["status"] == "axiom":
        return AXIOM_KIND[claim["axiom_kind"]] + "として置いた"
    if result["status"] == "unverifiable":
        return f"検証不能。{claim['unverifiable']}ので、公理として置いた"
    if claim.get("tactic") == "native_decide":
        return result["verdict"] + "。Lean が実行した計算の結果"
    if result["verdict"] == "真":
        return "真" + (f"。依存する公理は、{kinds(result['axioms'])}" if result["axioms"] else "")
    false_premises = [i for i in claim.get("premises", []) if claims[i]["result"].get("verdict") == "偽"]
    return "偽" + (f"。{'、'.join(false_premises)} が偽である" if false_premises else "")


def difference(declared_text: str, verified: dict) -> str:
    """宣言の値（Lean の文）と、検証される値で、違う項目。"""
    different = []
    for field, value in verified.items():
        declared = re.search(rf'\b{field} := ("[^"]*"|\[[^\]]*\]|\d+)', declared_text)
        if declared and json.loads(declared.group(1)) != value:
            different.append(f"{field} は、宣言が {declared.group(1).strip(chr(34))}、検証される値が {value}")
    return "。".join(different)


def claim_sentence(identifier: str, with_items: bool = True) -> str:
    claim = claims[identifier]
    first, items = sentences(claim["explanation"])
    text = f"{cid(identifier)}{tex(first)}" + ("".join(f"{tex(item)}。" for item in items) if with_items else "") + f"〔{tex(verdict(claim))}〕"
    # 偽になった一致の文には、違った項目を添える
    if claim["result"].get("verdict") == "偽" and not claim.get("premises") and "observedEnvironment" in claim["proposition"]:
        text += tex("違った項目: " + difference(declarations["C09"]["lean"], values["observedEnvironment"]) + "。")
    return text


mse = Fraction(values["verifiedTestMse"])
main = claims[schema["main_claim"]]
body = []
body.append("\\section{入力}\n研究の指示は、次の文である。「" + tex(schema["instruction"]) + "」")
body.append("\\section{メインの主張}\n" + claim_sentence(schema["main_claim"])
            + tex(f"検証される MSE の値は {float(mse):.2f}（小数第 3 位を四捨五入）で、3400 を" + ("下回る。" if mse < 3400 else "下回らない。")))
definitions = ["\\section{定義}\n工程を表す文を、次のように定義する。どの文も、共通の補題（L01）と、その工程の条件が、すべて成り立つことを指す。"
               "変数には、宣言の値か、前の工程で検証される値を入れる。\n\\begin{itemize}\\setlength{\\itemsep}{0pt}"]
for identifier in main["premises"]:
    claim = claims[identifier]
    conditions = [i for i in claim["premises"] if i != "L01"]
    definitions.append(f"\\item 「{tex(claim['word']['sentence'])}」とは、L01 と、{conditions[0]}〜{conditions[-1]} が、すべて成り立つことを指す。")
body.append("\n".join(definitions) + "\n\\end{itemize}")
lemma = claims["L01"]
body.append("\\section{共通の補題}\n" + claim_sentence("L01") + "\n\n" + tex("宣言の値: " + declarations["L01"]["explanation"])
            + "\n\n" + "\n".join(claim_sentence(i) for i in lemma["premises"]))
steps = ["\\section{工程ごとの主張と判定}"]
for identifier in main["premises"]:
    claim = claims[identifier]
    first, items = sentences(declarations[identifier]["explanation"])
    steps.append(f"\\paragraph{{{tex(claim['group'])}}}\n" + claim_sentence(identifier)
                 + "\n\n" + tex("宣言の値: " + first + "".join(f"{item}。" for item in items))
                 + "\n\n" + "\n".join(claim_sentence(i) for i in claim["premises"] if i != "L01"))
body.append("\n\n".join(steps))

counts = {}
for claim in schema["claims"]:
    result = claim["result"]
    label = result.get("verdict") or ("検証不能" if result["status"] == "unverifiable" else "公理")
    counts[label] = counts.get(label, 0) + 1
summary = tex(f"claims は {len(schema['claims'])} 個で、" + "、".join(f"{label} {count}" for label, count in counts.items()) + " である。")

document = r"""\documentclass[9pt,a4paper,twocolumn]{ltjsarticle}
\usepackage[top=20mm,bottom=22mm,left=17mm,right=17mm,columnsep=8mm]{geometry}
\usepackage{amsmath}
\usepackage[hidelinks]{hyperref}
% 各文の元になった claims の ID。スキーマ（claims.json、検証の結果を含む commit）の、その claim の行へリンクする
\newcommand{\schemaurl}{""" + REPOSITORY_URL + "/blob/" + sys.argv[1] + r"""/formal/claims.json}
\newcommand{\cid}[2]{\textsuperscript{\textsf{\scriptsize[\href{\schemaurl\#L#2}{#1}]}}}
\sloppy
\begin{document}

\twocolumn[{
\begin{center}
{\Large\bfseries 検証される MSE と 3400 の比較：引用したリポジトリのデータセットでの、工程ごとの主張と、その判定}\\[2mm]
{\normalsize auto-res2}
\end{center}
\vspace{3mm}
}]

この文書の文は、Lean で書いた claims の説明の文と、検証の結果から、機械的に作ったものである。文の前の番号は claims の ID で、スキーマの中のその claim へのリンクである。〔〕の中は、検証の結果である。""" + summary + "\n\n" + "\n\n".join(body) + "\n\n\\end{document}\n"
REPORT.mkdir(exist_ok=True)
(REPORT / "report.tex").write_text(document, encoding="utf-8")
missing = [claim["id"] for claim in schema["claims"] if f"\\cid{{{claim['id']}}}" not in document]
if missing:
    sys.exit(f"論文に出てこない claims: {missing}")
print(len(schema["claims"]), "claims を書いた")

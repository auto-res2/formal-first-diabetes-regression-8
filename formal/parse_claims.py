"""パーサー。スキーマ（claims.json）の claims の形式化から Spec.lean を書き出し、
検証器を呼び、Lean の値と定理のファイルを書き、Lean の出力から判定を読む。"""
import json
import re
from fractions import Fraction
from pathlib import Path

from verifiers import QUERIES

FORMAL = Path(__file__).parent
LEAN = FORMAL / "lean"
SCHEMA = FORMAL / "claims.json"
STANDARD_AXIOMS = ["propext", "Classical.choice", "Quot.sound"]
LITERAL = {
    "String": lambda value: json.dumps(value, ensure_ascii=False),
    "Bool": lambda value: str(bool(value)).lower(),
    "ℕ": lambda value: str(int(value)),
    "ℚ": lambda value: f"(({Fraction(value).numerator} : ℚ) / {Fraction(value).denominator})",
    "String × String": lambda value: f"({json.dumps(value[0], ensure_ascii=False)}, {json.dumps(value[1], ensure_ascii=False)})",
}
# proved% は、証明が通った定理だけを参照する。通らなかった定理は Lean が sorry で埋めて残すので、名前があるだけでは使えない
HEADER = ["import Spec", "import Values", "open Spec Values",
          "open Lean Elab Term in",
          "elab \"proved% \" theoremName:ident : term => do",
          "  let name ← realizeGlobalConstNoOverloadWithInfo theoremName",
          "  if (← collectAxioms name).contains ``sorryAx then throwError \"{name} は証明されていない\"",
          "  return mkConst name"]


def _structures() -> dict[str, list[tuple[str, str]]]:
    """Spec.lean にある構造体の、(項目の名前, 型) の並び。"""
    spec = (LEAN / "Spec.lean").read_text(encoding="utf-8")
    return {name: re.findall(r"^  (\w+) : (.+)$", body, re.M)
            for name, body in re.findall(r"^structure (\w+) where\n((?:  .*\n)+)", spec, re.M)}


def lean_literal(lean_type: str, value) -> str:
    if lean_type.startswith("List "):
        item_type = lean_type.removeprefix("List ").strip("()")
        return "[" + ", ".join(lean_literal(item_type, item) for item in value) + "]"
    if lean_type in LITERAL:
        return LITERAL[lean_type](value)
    # 構造体の値は、項目ごとの値をまとめたもの
    return "{ " + ", ".join(f"{field} := {lean_literal(field_type, value[field])}" for field, field_type in _structures()[lean_type]) + " }"


def _binders(signature: str) -> list[tuple[str, str]]:
    """明示の引数 (a b : T) を、(名前, 型) の組にする。"""
    return [(name, binder_type.strip()) for names, binder_type in re.findall(r"\(([^():]+):((?:[^()]|\([^()]*\))+)\)", signature)
            for name in names.split()]


def write_spec(record: dict) -> None:
    """スキーマから Spec.lean を書き出す。共通の記号、宣言（値の定義）、claims（lean_order の順）の順に並べる。"""
    claims = {claim["id"]: claim for claim in record["claims"]}
    blocks = [record["preamble"]] + [f"/-! {declaration['id']}（{declaration['group']}）の宣言: {declaration['explanation']} -/\n{declaration['lean']}"
                                     for declaration in record["declarations"]]
    blocks += ["\n".join(filter(None, [claims[i].get("definitions"), f"/-- {claims[i]['explanation']} -/", claims[i]["proposition"]]))
               for i in record["lean_order"]]
    (LEAN / "Spec.lean").write_text("import Mathlib\nimport Lean.Data.Json\n/-! claims.json から生成する。手で編集しない。 -/\n\nnamespace Spec\n\n"
                                    + "\n\n".join(blocks) + "\n\nend Spec\n", encoding="utf-8")


def load_schema() -> dict:
    """スキーマの宣言の部分（検証の結果を除いたもの）。命題の引数を読み足す。"""
    record = json.loads(SCHEMA.read_text(encoding="utf-8"))
    claims = {claim["id"]: claim for claim in record["claims"]}
    for claim in record["claims"]:
        claim.pop("result", None)
        signature = re.match(rf"abbrev {claim['id']}\b(.*?) : Prop :=", claim["proposition"], re.S).group(1)
        claim["arguments"] = [{"name": name, "type": binder_type} for name, binder_type in _binders(signature)]
        unknown = [a["name"] for a in claim["arguments"] if a["name"] not in record["variables"] and a["name"] not in _given(claim)]
        if unknown:
            raise ValueError(f"{claim['id']}: 値の取り方が claims.json に無い: {unknown}")
    for variable in record["variables"].values():
        variable.pop("verified", None)
    # 抜けを止める
    if sorted(record["lean_order"]) != sorted(claims):
        raise ValueError("lean_order が、claims と一致しない")
    position = {name: n for n, name in enumerate(record["lean_order"])}
    late = [f"{claim['id']} ← {i}" for claim in record["claims"] for i in claim.get("premises", []) if position[i] >= position[claim["id"]]]
    if late:
        raise ValueError(f"前提が、それを使う claim より後にある: {late}")
    used = " ".join(value for claim in record["claims"] for value in claim.get("declared", {}).values())
    unused = [declaration["id"] for declaration in record["declarations"] if f"{declaration['id']}.value" not in used]
    if unused:
        raise ValueError(f"宣言が、どの claim にも使われていない: {unused}")
    return record


def stored(record: dict) -> dict:
    """スキーマに書くもの。読み足したもの（命題の引数）は書かない。"""
    return record | {"claims": [{k: v for k, v in claim.items() if k != "arguments"} for claim in record["claims"]]}


def _query(repository: str, mode: str, name: str, variable: dict):
    return QUERIES[variable["verifier"]][variable["query"]](repository, mode, name, **variable.get("args", {}))


def query_values(record: dict, repository: str, mode: str) -> tuple[dict, dict[str, str]]:
    """変数を、検証器に問い合わせる。(JSON の値, 取れなかった理由) を返す。"""
    values, errors = {}, {}
    for name, variable in record["variables"].items():
        try:
            values[name] = _query(repository, mode, name, variable)
        except Exception as error:  # 取れなかった値を使う claim だけを、未検証にする
            errors[name] = str(error)
    return values, errors


def write_values(record: dict) -> None:
    """検証される値から、Values.lean を書く。"""
    lines = ["import Spec", "/-! 検証される値。parse_claims.py が生成する。手で編集しない。 -/", "namespace Values", "open Spec"]
    for name, variable in record["variables"].items():
        if "verified" in variable:
            lines.append(f"def {name} : {variable['type']} := {lean_literal(variable['type'], variable['verified']['value'])}")
    (LEAN / "Values.lean").write_text("\n".join(lines + ["end Values", ""]), encoding="utf-8")


def _given(claim: dict) -> dict:
    """引数に入れるもの。declared は宣言の値（C03.value など）、received は前の工程で検証される値の名前。"""
    return claim.get("declared", {}) | claim.get("received", {})


def _needed(claim: dict) -> set[str]:
    """claim が使う、検証される値の名前。"""
    return {a["name"] for a in claim["arguments"]} - set(_given(claim)) | set(claim.get("received", {}).values())


def _statement(claim: dict) -> str:
    given = _given(claim)
    return " ".join([claim["id"]] + [given.get(argument["name"], argument["name"]) for argument in claim["arguments"]])


def _proof(claim: dict) -> str:
    return f"{claim['id']}_axiom" if claim["kind"] == "axiom" else f"{claim['id']}_holds"


def candidates(record: dict, available: set[str]) -> list[str]:
    """各 claim の、真である定理と偽である（否定の）定理。通ったほうが判定になる。値が揃った claim だけを書く。"""
    claims = {claim["id"]: claim for claim in record["claims"]}
    axioms, leaves, derived = [], [], {}
    for claim in record["claims"]:
        name, statement = claim["id"], _statement(claim)
        if not _needed(claim) <= available:
            continue
        if claim["kind"] == "axiom":
            # 公理は、検証される値に対してだけ宣言する
            axioms.append(f"axiom {name}_axiom : {statement}")
            leaves.append(f"#print axioms {name}_axiom")
        elif claim["kind"] == "derived":
            # 命題は、前提の「かつ」（comparison があれば、最後に値の比較が 1 つ付く）。真は、前提の証明を並べる。偽は、偽の前提が 1 つあれば足りる
            premises, compared = claim["premises"], claim.get("comparison", False)
            count = len(premises) + compared
            part = lambda n: "h" + ".2" * n + (".1" if n < count - 1 else "")
            proofs = [_proof(claims[i]) for i in premises] + ["by decide +kernel"] * compared
            refutations = [f"| exact (proved% {i}_fails) {part(n)}" for n, i in enumerate(premises)]
            if compared:
                refutations.append(f"| exact absurd {part(count - 1)} (by decide +kernel)")
            derived[name] = [f"theorem {name}_holds : {statement} := " + (proofs[0] if count == 1 else "⟨" + ", ".join(proofs) + "⟩"),
                             f"theorem {name}_fails : ¬ ({statement}) := fun h => by first " + " ".join(refutations),
                             f"#print axioms {name}_holds", f"#print axioms {name}_fails"]
        else:
            # 引用するリポジトリのスキーマを読む命題は、計算が kernel には重いので、Lean が実行した結果で決める（native_decide）
            tactic = claim.get("tactic", "decide +kernel")
            leaves += [f"theorem {name}_holds : {statement} := by {tactic}",
                       f"theorem {name}_fails : ¬ ({statement}) := by {tactic}",
                       f"#print axioms {name}_holds", f"#print axioms {name}_fails"]
    # 導く claims は、lean_order の順（前提が先）に置く
    return axioms + leaves + [line for name in record["lean_order"] if name in derived for line in derived[name]]


def read_axioms(lean_output: str) -> dict[str, list[str] | None]:
    """定理ごとの、依存する公理。証明が通らなかった定理は sorryAx に依存する。出力に無い定理は None。"""
    flat = re.sub(r"\s+", " ", lean_output)
    short = lambda name: name.removeprefix("Spec.")
    axioms = {short(name): [] for name in re.findall(r"'([\w.]+)' does not depend on any axioms", flat)}
    axioms |= {short(name): [short(axiom) for axiom in listed.split(", ")]
               for name, listed in re.findall(r"'([\w.]+)' depends on axioms: \[([^\]]*)\]", flat)}
    return axioms


def judge(record: dict, axioms: dict, errors: dict[str, str]) -> dict[str, dict]:
    """claim ごとの結果。真か偽かは、通った定理で決まる。公理に置いた claim は、公理の種類を返す。"""
    declared = {f"{claim['id']}_axiom" for claim in record["claims"] if claim["kind"] == "axiom"}
    allowed = set(record["axioms"]) | declared
    results = {}

    # native_decide は、定理ごとに「Lean が実行した結果は真だった」という公理を置く。その claim の分だけを認める
    computed = tuple(f"{claim['id']}_{verdict}._native.native_decide." for claim in record["claims"] if claim.get("tactic") == "native_decide"
                     for verdict in ("holds", "fails"))

    def passed(name: str) -> list[str] | None:
        used = axioms.get(name)
        return used if used is not None and "sorryAx" not in used and all(a in allowed or a.startswith(computed) for a in used) else None

    for claim in record["claims"]:
        name = claim["id"]
        lacking = sorted(_needed(claim) & set(errors))
        if lacking:
            results[name] = {"status": "unverified", "reason": "値が取れない: " + "、".join(f"{n}（{errors[n]}）" for n in lacking)}
        elif claim["kind"] == "axiom":
            # 検証器が無くて置いた公理は unverifiable、仕組みへの信頼として置いた公理は axiom
            results[name] = {"status": "unverifiable" if claim["axiom_kind"] == "unverifiable" else "axiom", "axiom_kind": claim["axiom_kind"],
                             "axiom": f"{name}_axiom" if axioms.get(f"{name}_axiom") is not None else None}
        elif (used := passed(f"{name}_holds")) is not None:
            results[name] = {"status": "verified", "verdict": "真", "axioms": sorted(set(used) - set(record["axioms"]))}
        elif (used := passed(f"{name}_fails")) is not None:
            results[name] = {"status": "verified", "verdict": "偽", "axioms": sorted(set(used) - set(record["axioms"]))}
        else:
            results[name] = {"status": "inconclusive"}
    # inconclusive の理由: 成り立たなかった前提
    for claim in record["claims"]:
        result = results[claim["id"]]
        if result["status"] != "inconclusive":
            continue
        failed = [i for i in claim.get("premises", []) if not results[i].get("axiom") and results[i].get("verdict") != "真"]
        result["reason"] = ("成り立たなかった前提: " + "、".join(failed)) if failed else "真の定理も偽の定理も通らなかった"
    return results


def write_theorems(record: dict, results: dict, available: set[str]) -> None:
    """判定が付いた命題を、真なら定理、偽なら否定の定理として Theorems.lean に書く。"""
    keep = {f"{name}_{'holds' if result['verdict'] == '真' else 'fails'}" for name, result in results.items() if "verdict" in result}
    lines = HEADER + ["/-! 各命題の判定。parse_claims.py が生成する。手で編集しない。 -/"]
    for line in candidates(record, available):
        theorem = re.match(r"theorem ([\w.]+)", line)
        if line.startswith("axiom ") or (theorem and theorem.group(1) in keep):
            lines.append(line)
    # 最後に言うこと（メインの claim が成り立つか）に、名前を付ける
    claims = {claim["id"]: claim for claim in record["claims"]}
    main = record["main_claim"]
    if "verdict" in results[main]:
        holds = results[main]["verdict"] == "真"
        statement = _statement(claims[main])
        lines.append(f"theorem main_claim : {statement if holds else f'¬ ({statement})'} := {main}_{'holds' if holds else 'fails'}")
    (LEAN / "Theorems.lean").write_text("\n".join(lines) + "\n", encoding="utf-8")

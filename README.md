# formal-first-diabetes-regression-8

「ML研究の信頼性条件」の表のとおりに、コードの条件、乱数の条件、記録の条件を検証する試行。実験の中身と、引用の形は、[formal-first-diabetes-regression-7](https://github.com/auto-res2/formal-first-diabetes-regression-7) と同じ。実験の前に、Lean で宣言する。

研究の指示: 論文「検証される MSE と 3400 の比較：工程ごとの主張と、その判定」が使用したデータセットに線形回帰モデルを当てはめ、テストデータに対する MSE が 3400 を下回るかを調べる

```
C01（メインの claim）: C03〜C10 がすべて成り立ち、検証される MSE < 3400
├─ L01 共通の補題 ─ R01〜R05
├─ C03 データセット X をダウンロードする ─ L01、R06〜R12
├─ C04 データセット X を、関数 F で読み込む ─ L01、R13〜R21
├─ C05 データセット X を、関数 F で分割する ─ L01、R22〜R34
├─ C06 モデル M を、データ D で、関数 F で学習する ─ L01、R35〜R42
├─ C07 モデル M で、データ D を、関数 F で推論する ─ L01、R43〜R50
├─ C08 予測値 P と正解 Y から、評価指標を、関数 F で計算する ─ L01、R51〜R59
├─ C09 計算環境 E を使用する ─ L01、R60〜R69
└─ C10 コードと依存ライブラリ K を使用する ─ L01、R70〜R74
```

## formal-first-diabetes-regression-7 との違い

- コードの条件: 「宣言した〜の関数は、信頼できる」を、仕様 S についての 2 行に替える（読み込み、分割、学習、推論、評価指標の計算）
  - 仕様 S は、研究の指示（〜の方法）を表す
  - 宣言した〜の関数のコードは、仕様 S のとおりに書かれている
  - 仕様 S は、工程ごとの宣言の値に入れる（`C04.specification` 〜 `C08.specification`）。判定する検証器（形式化の忠実性検証）が無いので、2 行とも検証不能に置く
- 乱数の条件: 「乱数生成器は、指定したアルゴリズムで乱数を生成する」を、「検証される乱数生成器（ライブラリの生成器の名前）は、宣言と一致する」に替える
  - 記録の処理が、関数の呼び出しの間に使われた乱数生成器の名前を書く。Lean が、宣言と比べる
- artifact への記録条件: 実験のプロセスの中で記録した値の行を、公理（AIRAS の仕組み）に置く
- 共通の補題に、2 行を足す
  - 宣言は、実験の run が始まる前の commit に含まれている（実験の run が起動された commit にある宣言と、検証する宣言を、チェックサムで比べる）
  - 実験コードは、記録の処理に干渉していない（検証器が無いので、検証不能に置く）

## 前提

- 引用するリポジトリの記録（スキーマにある定義、値、判定）を、信用する

## 置いてあるもの

- スキーマ: [`formal/claims.json`](formal/claims.json)（共通の記号、宣言、claims の形式化、値の取り方。検証の結果もここに書く）
  - claim 1 つが Lean の命題 1 つで、命題の名前が claim の ID
  - `formal/lean/Spec.lean` は、ここから生成する（commit しない）
- 実験コード: [`src/run_experiment.py`](src/run_experiment.py)（記録を取る処理は持たない）
- artifact への記録: 実験コードの外で行う
  - [`formal/cli.py`](formal/cli.py) の `execute`: データのダウンロード、計算機の計測、実行中のプロセスの計測、言語と依存ライブラリの版の記録（実験のプロセスの外）
  - [`formal/observe/sitecustomize.py`](formal/observe/sitecustomize.py): 宣言された関数の呼び出し（引数、渡されたデータのチェックサム、返した値、使われた乱数生成器の名前）の記録（実験のプロセスの中）
- 実行の設定: [`formal/execution.json`](formal/execution.json)
- artifact からの読み取り: [`formal/verifiers.py`](formal/verifiers.py)（artifact の digest を照合し、決められた場所から値を読む）
- 引用するリポジトリの取り出し: [`.github/workflows/verify_claims.yml`](.github/workflows/verify_claims.yml)（宣言が指定するリポジトリを、指定した commit で取り出す。その中のスキーマを、Lean が取り込む）
- 判定: [`formal/parse_claims.py`](formal/parse_claims.py)（読んだ値を Lean の値に直し、claim ごとに、真の定理と偽の定理のどちらが通るかを見る）

## 手順

1. 実行に関するものを commit する（実験コード、依存の固定、実行の設定、記録の処理）
2. その commit を指定して、claims を宣言する
3. GitHub Actions の `run_experiment` で実験を実行する（`sanity` は合成データでの試運転、`full` は本番）
4. GitHub Actions の `verify_claims` で、artifact から値を読み、引用するリポジトリを取り出して、Lean で判定する

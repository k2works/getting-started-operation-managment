# Docs Update Log

## 2026-12-03
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 18 章 格子の計算と商圏](/article/operation-management-programming/18-grids-and-trade-area.md)、[第 19 章 組合せと配送のルート](/article/operation-management-programming/19-combinations-and-delivery.md)、[第 20 章 売場の運営と復習](/article/operation-management-programming/20-store-review.md) を追加し、索引と MkDocs のナビゲーションに登録。全 20 章がそろった（claude-code）
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 14 章 グラフと PERT](/article/operation-management-programming/14-graph-and-pert.md)、[第 15 章 並べ替えと日程計画](/article/operation-management-programming/15-sorting-and-scheduling.md)、[第 16 章 表の集計と工場のレイアウト](/article/operation-management-programming/16-tables-and-layout.md)、[第 17 章 設備の効率と信頼性](/article/operation-management-programming/17-equipment-and-review.md) を追加し、索引と MkDocs のナビゲーションに登録（claude-code）
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 11 章 pandas と ABC 分析](/article/operation-management-programming/11-pandas-and-abc-analysis.md)、[第 12 章 バスケット分析と RFM 分析](/article/operation-management-programming/12-basket-and-rfm-analysis.md)、[第 13 章 商品予算計画](/article/operation-management-programming/13-merchandise-budget.md) を追加し、索引と MkDocs のナビゲーションに登録。サンプルコードに架空の店舗の共通データ（POS の明細・商品表・部門別の実績）と pandas を追加（claude-code）
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 9 章 NumPy と需要予測](/article/operation-management-programming/09-numpy-and-demand-forecast.md) と [第 10 章 SciPy と品質管理](/article/operation-management-programming/10-scipy-and-quality-control.md) を追加し、索引と MkDocs のナビゲーションに登録。サンプルコードに架空の工場の共通データ（需要・検査）を追加（claude-code）
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 7 章 図の描き方と在庫の発注方式](/article/operation-management-programming/07-plotting-and-inventory.md) と [第 8 章 乱数と安全在庫](/article/operation-management-programming/08-random-and-safety-stock.md) を追加し、索引と MkDocs のナビゲーションに登録（claude-code）

## 2026-12-02
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) に、[第 2 章 型と変数、値入率](/article/operation-management-programming/02-data-types-and-markup.md)、[第 3 章 リストと辞書、JAN コード](/article/operation-management-programming/03-containers-and-jan-code.md)、[第 4 章 関数と標準時間](/article/operation-management-programming/04-functions-and-standard-time.md)、[第 5 章 制御フローとラインバランシング](/article/operation-management-programming/05-control-flow-and-line-balancing.md)、[第 6 章 モジュールと MRP](/article/operation-management-programming/06-modules-and-mrp.md) を追加し、索引と MkDocs のナビゲーションに登録（claude-code）
* **Creation**: 連載 [運営管理のためのプログラミング入門](/article/operation-management-programming/index.md) を新規作成。[この記事の読み方](/article/operation-management-programming/how-to-read.md) と [第 1 章 準備とはじめてのテスト](/article/operation-management-programming/01-preparation-and-first-test.md) を追加し、[記事索引](/article/index.md) の方針文を、このリポジトリの記事と外部リンクの 2 区分に変更。MkDocs のナビゲーションに登録し、`pymdownx.details` を有効化（claude-code）
* **Creation**: 連載「運営管理のためのプログラミング入門」の執筆計画 `docs/article/operation-management-programming/outline.md` を作成（サイトには載せない）。手元の参照資料 `docs/article/運営管理*.md` を Git とサイトから除外し、`article/*/outline.md` をサイトから除外（claude-code）

## 2026-12-01
* **Update**: [テンプレートの README](/template/README.md) と [アプリケーション開発環境セットアップ手順書](/template/アプリケーション開発環境セットアップ手順書.md) の Node.js の前提バージョンを 26 に更新（claude-code/claude-sonnet-5-5）

## 2026-11-28
* **Creation**: [関数型プログラミングガイド（TypeScript 編）](/reference/関数型プログラミングガイド_TypeScript編.md) を作成（claude-code/claude-sonnet-5-5）
* **Update**: TypeScript 編の追加に合わせて、[リファレンス索引](/reference/index.md) と MkDocs のナビゲーションに登録し、[Kotlin 編](/reference/関数型プログラミングガイド_Kotlin編.md)・[Rust 編](/reference/関数型プログラミングガイド_Rust編.md)・[Scala 編](/reference/関数型プログラミングガイド_Scala編.md) の参考資料にリンクを追加。TypeScript 編の参考資料にあった、存在しないファイルへのリンクを削除（claude-code/claude-sonnet-5-5）

## 2026-10-03
* **Update**: プロジェクト別 7 カテゴリ（requirements/design/development/operation/adr/journal/review）のカテゴリ索引を「プロジェクト一覧」表の形式に変更し、ドキュメント一覧は `apply-docs-structure` のテンプレートから作る `<category>/<project>/index.md` に移動。[ジャーナル](/journal/index.md) の索引を新規作成し、[ドキュメント構成ガイド](/reference/ドキュメント構成ガイド.md) の追加手順を更新（claude-code/claude-opus-5-5）
* **Update**: MkDocs のナビゲーションをプロジェクト単位で折りたためるように変更（`navigation.sections` を外し、add-project が nav にプロジェクトのグループを追加）。[ドキュメント構成ガイド](/reference/ドキュメント構成ガイド.md) に nav の規約を追記（claude-code/claude-opus-5-5）

## 2026-09-26
* **Creation**: [BDD導入ガイド](/reference/BDD導入ガイド.md) を作成（claude-code/claude-opus-5）

## 2026-09-12
* **Verification**: [AI-DLC用語集](/reference/AI-DLC用語集.md) を human:kakimomokuri が検証
* **Verification**: [コーディングとテストガイド_AI-DLC版](/reference/コーディングとテストガイド_AI-DLC版.md) を human:kakimomokuri が検証
* **Verification**: [ユースケース作成ガイド_AI-DLC版](/reference/ユースケース作成ガイド_AI-DLC版.md) を human:kakimomokuri が検証
* **Verification**: [リリース・イテレーション計画ガイド_AI-DLC版](/reference/リリース・イテレーション計画ガイド_AI-DLC版.md) を human:kakimomokuri が検証
* **Verification**: [開発ガイド_AI-DLC版](/reference/開発ガイド_AI-DLC版.md) を human:kakimomokuri が検証
* **Verification**: [AI-DLC導入ガイド](/reference/AI-DLC導入ガイド.md) を human:kakimomokuri が検証
* **Creation**: [AI-DLC 用語集](/reference/AI-DLC用語集.md) を新規作成。論文・参照実装・本プロジェクトの AI-DLC 版ガイドの用語を 6 区分で定義し、XP・Scrum との対応表と参照先を追加。`CLAUDE.md` の参照表にも登録。
* **Creation**: [開発ガイド（AI-DLC 版）](/reference/開発ガイド_AI-DLC版.md) を新規作成。XP 版の開発ライフサイクル（分析・開発・運用・構築・配置）を AI-DLC の 3 フェーズで読み替え、各活動で AI が生成し人が検証するものを定義。AI-DLC 版ガイド 4 本と XP 版ガイドの対応表を追加。あわせて `CLAUDE.md` に AI-DLC を採用する旨と守るべき 6 原則を明記し、ペルソナの参照先を開発ガイド（AI-DLC 版）に変更。
* **Creation**: [コーディングとテストガイド（AI-DLC 版）](/reference/コーディングとテストガイド_AI-DLC版.md) を新規作成。XP 版の章構成を保ちながら、TDD の三原則を AI に守らせる Bolt 開発フロー、承認ゲートの密度選択、AI 向けのアプローチ指示、ステップ計画、Red/Green/Refactor 各フェーズの人の検証観点、AI 生成コード固有の品質観点、ソース束縛レビュー、テスト戦略の水準、ガードレール化、quick-cement としての技術的負債、開発スキルの読み替え表を定義。
* **Creation**: [ユースケース作成ガイド（AI-DLC 版）](/reference/ユースケース作成ガイド_AI-DLC版.md) を新規作成。XP 版の章構成を保ちながら、Mob Elaboration によるユースケース作成手順、12 ステップの AI と人の分担、トレーサビリティ項目を加えたテンプレート、セマンティクス密度、AI 生成ユースケースの検証観点、ブラウンフィールドのリバースエンジニアリング、プロンプトパターン、分析スキルの読み替え表を定義。
* **Creation**: [リリース・イテレーション計画ガイド（AI-DLC 版）](/reference/リリース・イテレーション計画ガイド_AI-DLC版.md) を新規作成。XP 版の章構成を保ちながら、Intent → Unit → Bolt の計画階層、承認駆動の Bolt 計画、エントロピー評価による見積もり、完了 Unit 数・ゲート通過数・リードタイムによる進捗管理、リスク台帳、Bolt 終了報告テンプレート、計画スキルの読み替え表を定義。
* **Update**: [AI-DLC 導入ガイド](/reference/AI-DLC導入ガイド.md) を一次情報（Method Definition Paper・aidlc-workflows ユーザーガイド）で精査し拡充。10 の基本原則、成果物定義（Intent・Unit・Bolt・Domain/Logical Design・Deployment Unit）、Inception の 6 成果物、グリーンフィールド／ブラウンフィールド実践例、付録 A のプロンプトパターン、参照実装の 5 フェーズ 33 ステージ・スコープ・エージェント・承認ゲート・監査ログ、33 ステージと Skills の対応表を追加。
* **Creation**: [AI-DLC 導入ガイド](/reference/AI-DLC導入ガイド.md) を新規作成。AI-DLC の概要・コア原則・3 フェーズ・ベストプラクティスを整理し、XP と Skills 体系への対応表と段階的な導入ステップを定義。

## 2026-08-26
* **Verification**: [ドキュメント構成ガイド](/reference/ドキュメント構成ガイド.md) を human:kakimomokuri が検証
* **Update**: ドキュメント構成ガイドを更新。docs/review を共通からプロジェクト別カテゴリに変更（プロジェクト別は 7 カテゴリに）。
* **Creation**: ドキュメント構成ガイドを新規作成。単一企業・統合戦略・複数プロジェクトのコンセプトと apps/ との対応規約を定義。

## 2026-08-25
* **Update**: リンク切れ 53 件を修正。`grokking-concurrency` のサンプルコード参照をインラインコード表記に統一、`functional-desgin-ppp/elixir` の目次 6〜10 章を実際の章構成に合わせて書き直し、[Codex CLI MCP アプリケーション開発フロー](/reference/CodexCLIMCPアプリケーション開発フロー.md) の関連ドキュメントを実在ガイドに付け替え、未執筆の付録は「未作成」と明記。`template/まずこれを読もうリスト.md` の 10 件はコピー先基準のパスのため据え置き。
* **Migration**: `docs/` を OKF v0.2 の知識バンドルに移行。601 件のコンセプト（Article 552 件・Reference 31 件・Template 18 件）に `type`・`title`・`description`・`tags`・`generated` を付与し、ルート `index.md` に `okf_version: "0.2"` を宣言。本文は変更していない。Wiki.js 由来のフロントマターは OKF 形式に併合した。

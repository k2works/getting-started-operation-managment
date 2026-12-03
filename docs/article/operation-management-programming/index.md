---
type: Article
title: "運営管理のためのプログラミング入門"
description: "生産管理と店舗・販売管理の基本の式と手順を題材に、Python の基礎・可視化・数値計算・データ分析をテストを書きながら学ぶ記事シリーズ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 運営管理のためのプログラミング入門

工場の生産管理と、店舗・販売管理の基本の式と手順を題材に、Python を学ぶ記事シリーズです。式と手順を自分の手でコードにして、テストで確かめ、Jupyter Notebook のスライダーで値を動かしながら、運営管理とプログラミングを同時に身につけます。

章の進め方は、[この記事の読み方](how-to-read.md) を参照してください。

## 対象読者と前提

- 生産管理・店舗運営・物流の基本を学びたい学生・社会人の方
- プログラミングは未経験でかまいません。第 1 章で、環境の準備から説明します
- 生産管理や小売業の知識は要りません。必要な分は、章の中で説明します

この連載は学習用の教材です。実務の生産・店舗・物流の判断や、法令の適用の判断を示すものではありません。

## サンプルコード

サンプルコードは `apps/operation-management-programming/python/` にあります。

| ディレクトリ | 中身 |
| :--- | :--- |
| `practice/chapterNN/` | **自分のコードを書く場所**（章ごとに、自分で作ります） |
| `lib/chapterNN/` | 各章の完成した実装（答え合わせ用） |
| `test/chapterNN/` | 各章の完成したテスト（答え合わせ用） |
| `notebooks/` | 数字を動かして試す Jupyter Notebook |

## 章構成

全 20 章の 5 部構成です。全 20 章を公開しています。

### 第 1 部: Python の基礎と生産の基本の式

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 1 章](01-preparation-and-first-test.md) | 生産性・歩留り・稼働率 | 環境の準備、pytest |
| [第 2 章](02-data-types-and-markup.md) | 値入率（売価基準と原価基準） | 型と変数 |
| [第 3 章](03-containers-and-jan-code.md) | JAN コードのチェックデジット | リストと辞書、文字列 |
| [第 4 章](04-functions-and-standard-time.md) | 標準時間と運搬の分析 | 関数 |
| [第 5 章](05-control-flow-and-line-balancing.md) | ラインバランシング | 制御フロー |
| [第 6 章](06-modules-and-mrp.md) | MRP（資材所要量計画） | モジュール、例外、データクラス |

### 第 2 部: 可視化とシミュレーション

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 7 章](07-plotting-and-inventory.md) | 経済的発注量と発注方式 | matplotlib |
| [第 8 章](08-random-and-safety-stock.md) | 安全在庫とワークサンプリング | 乱数 |

### 第 3 部: 数値計算とデータ分析

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 9 章](09-numpy-and-demand-forecast.md) | 需要予測 | NumPy |
| [第 10 章](10-scipy-and-quality-control.md) | 管理図と抜取検査 | SciPy |
| [第 11 章](11-pandas-and-abc-analysis.md) | POS データの ABC 分析 | pandas |
| [第 12 章](12-basket-and-rfm-analysis.md) | バスケット分析と RFM 分析 | pandas の集約と図 |
| [第 13 章](13-merchandise-budget.md) | 商品予算計画 | 復習 |

### 第 4 部: 計画と工場のアルゴリズム

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 14 章](14-graph-and-pert.md) | PERT とクリティカルパス | グラフ |
| [第 15 章](15-sorting-and-scheduling.md) | ジョンソン法とガントチャート | 並べ替えと横棒グラフ |
| [第 16 章](16-tables-and-layout.md) | 工場のレイアウトと VE | 表の集計 |
| [第 17 章](17-equipment-and-review.md) | 設備総合効率と信頼性 | 総合演習 |

### 第 5 部: 店舗と物流

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 18 章](18-grids-and-trade-area.md) | 商圏と店舗の立地 | NumPy の格子と図 |
| [第 19 章](19-combinations-and-delivery.md) | 配送のルートと物流の指標 | 組合せ |
| [第 20 章](20-store-review.md) | 客単価の分解と陳列 | 総合演習 |

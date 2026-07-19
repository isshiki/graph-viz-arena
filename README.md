# graph-viz-arena

同一データを5つのJavaScriptグラフ可視化ライブラリ（vis-network / force-graph / Cytoscape.js / Sigma.js / D3.js）で実装し、見た目・操作感・スケール耐性を比較するデモ集です。

Qiita記事「[Obsidian風グラフビューを5つのJavaScriptライブラリで比較実装した](https://qiita.com/isshiki/items/7901b1863fd6c1c31d5b)」の付属資料です。

**ライブデモ:** https://isshiki.github.io/graph-viz-arena/

![デモのトップページ](screenshots/00-top.png)

## 使い方

リポジトリを取得して `index.html` をブラウザで開くだけです（ビルド不要）。
各ライブラリはCDN（unpkg / cdnjs）から読み込むため、表示にはインターネット接続が必要です。

## デモ一覧

| ファイル | 内容 |
|---|---|
| `index.html` | 入口（全デモへのリンク） |
| `preview-vis-network.html` | vis-network 基本実装 |
| `preview-force-graph.html` | force-graph 基本実装（ホバーで隣接ハイライト） |
| `preview-cytoscape.html` | Cytoscape.js 基本実装（coseレイアウト） |
| `preview-sigma.html` | Sigma.js 基本実装（ForceAtlas2 + WebGL） |
| `preview-d3.html` | D3.js (d3-force) SVG自作実装 |
| `preview-vis-advanced.html` | vis-network標準のクラスタリング＋編集UIデモ |

各プレビューはヘッダーのセレクタで **×1（172ノード）/ ×10（1,720）/ ×100（17,200）** にスケール切替でき、表示までの実測時間がステータス欄に表示されます。

## 共通仕様

- 全プレビューが同じ `graph-data.js` を読み込む（実装コードの比較を公平にするため）
- クリック: 詳細パネル表示 / ダブルクリック: npmパッケージページを開く
- 実装はライブラリ読み込みを除き1ファイル完結・依存なし

## データについて

デモデータは**比較対象ライブラリ自身のnpm依存関係グラフ**です（ノード=パッケージ、エッジ=依存関係、色=エコシステム）。

再生成する場合:

```bash
# 1) 空ディレクトリで依存ツリーだけ解決（ダウンロードなし）
npm install --package-lock-only vis-network force-graph cytoscape sigma@3 d3 echarts graphology \
    3d-force-graph react-force-graph cytoscape-fcose cytoscape-dagre cytoscape-cola \
    cytoscape-popper graphology-library vis-timeline

# 2) グラフデータを生成
python3 tools/build-graph-from-lock.py package-lock.json .
```

生成時に使った `package.json` / `package-lock.json` は `tools/npm-package.json` / `tools/npm-package-lock.json` として同梱しています。

`graph-data.json` と同じスキーマ（`nodes[].id/label/title/type/group/status/url/color`、`edges[].from/to`）のJSONを用意すれば、任意のデータに差し替えられます。

## スケールテストの注意

×100（17,200ノード）は実装方式による差が大きく出ます。特に **D3（SVG実装）の×100はブラウザがクラッシュ同然になった報告があります**。保存していない作業があるブラウザでは実行しないでください。

## ライセンス

Apache License 2.0（[LICENSE](LICENSE) 参照）

デモデータ（npm依存関係グラフ）は npm レジストリの公開メタデータ（パッケージ名・バージョン・依存関係）から生成しています。

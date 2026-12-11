# UMM ZU RECORDS 新入荷チェック

NEWTONE版の画面・チェック・プール・Apple Music検索を引き継いだ独立版。

## 起動
Python 3.11以上（追加パッケージ不要）。
```sh
python scraper.py
python -m http.server 8000
```
http://localhost:8000/ を開く。data.json は初回取得済みデータを含む場合はそのまま閲覧できる。

## 取得仕様
- Shopifyの公開 New Arrivals コレクション JSONをページ送りし、商品IDで重複排除。
- published_at（日本時間）を日付として採用。店側の実際の入荷日時とは限らない。
- 商品名・画像・形式・タグ・在庫フラグはJSON、アーティスト・レーベルは商品カード/商品ページHTMLから取得。
- 中古盤中心の店舗なので中古・売り切れも対象。中古判定の確実な共通項目がないためUSEDバッジは付けない。
- 初回は現在のNew Arrivals全件。以降は新しい商品IDを追加し、既存商品情報・チェック履歴を維持する。コレクションから消えた過去商品や同一IDの再入荷の完全な追跡はできない。
- 取得失敗時には既存データを変更しない。大量取得は行わない。

## GitHub Pages
このディレクトリを **新規リポジトリ** に置き、Settings > Pages の Deploy from a branch で main / root を指定。
ActionsのDaily Updateは毎朝7時JSTに実行（手動実行も可能）。GitHubのスケジュールは遅れることがある。

## 状態保存
既定では端末ローカル保存。NEWTONEの保存キー、Worker、バックアップは一切使用しない。
設定画面でJSONバックアップをエクスポート・インポート可能。
同期はオプション。state-workerの独立KVとWorkerを用意し、index.htmlのSYNC_API_BASEに新しいURL、SYNC_KEYに十分長いランダムな専用キーを指定。
元Workerは認証のない個人利用向け設計なので、公開運用ではアクセス制限が必要。同期未設定でも全基本機能が使える。
日付削除は端末/同期状態に非表示マークを保持する方式（GitHubのデータそのものは消さない）。

## 由来
dechnobow/newtone-checklist, commit 53f0ffb (読み取りのみ)。旧仕様書と実コードの異なる箇所は実コードを優先。

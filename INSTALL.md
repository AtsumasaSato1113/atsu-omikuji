# エージェント向けの接続手順

1. [connector.json](connector.json) を読み、HTTPSの接続先が `connector.atsu1113.net` であることを利用者に示します。初回の利用者には [招待登録](https://connector.atsu1113.net/signup) を案内します。
2. ホストに応じて次の方法で接続します。APIキーは利用者本人が専用の入力画面で入力します。会話、ツール引数、設定ファイル、コマンド履歴にキーを入れないでください。
3. 接続時は接続確認を1回だけ実行します。`connected` を受け取ったら準備完了です。利用者がおみくじを希望したときにサーバーを1回呼び、返った値をそのまま伝えます。再試行や引き直しには別の結果が返る場合があるので、成否が不明なときは自動で引き直さず案内します。

## Codexの場合

[codex.toml](codex.toml) のサーバー設定を利用者のCodex設定に追加します。入っているのはサーバーのURLと公開のOAuthスコープ名です。既存設定を上書きせずマージし、ホストがインストール確認や再起動を求めた場合はその画面を利用者に案内します。

MCP設定から認証を開始し、通常のブラウザーで開かれる `https://connector.atsu1113.net/connect` に本人がキーを貼り付けて接続を許可します。CLIで認証する場合は `codex mcp login atsu_omikuji --scopes connector:check,omikuji:draw` を使えます。APIキーの値はこのコマンドに入力しません。OAuthトークンは5分有効です。期限切れや権限不足の場合は認証を案内します。 [CodexのMCP設定](https://learn.chatgpt.com/docs/extend/mcp?surface=app)

認証後、`check_connection` を引数なしで1回呼びます。おみくじは `draw_omikuji` を引数なしで呼び、`fortune` の値を使います。

## 保管庫からHTTPS APIを呼べる場合

利用者別の保管庫に公開の参照名 `ATSU_CONNECTOR_API_KEY` を登録します。保管庫を読める信頼済みの実行部分に限って [omikuji_helper.py](omikuji_helper.py) を読み込み、保管庫の読み出し機能をコールバックとして渡します。モデル側には `check_connection` と `draw_omikuji` の操作と結果だけを公開します。ヘルパーは登録済みのHTTPSホストに、`Authorization: Bearer <APIキー>` を付けて直接送信します。

ホストに利用者別の秘密入力・保管機能も対応するMCP認証もない場合は、ブラウザー版の利用を案内します。

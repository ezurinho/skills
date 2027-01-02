---
name: codex-imagegen
description: Generate or edit images by delegating to the Codex CLI's built-in imagegen ($imagegen) skill. Use whenever the user wants to create, draw, generate, or edit an image / picture / icon / logo / banner / poster / illustration / sprite / mockup / placeholder art, including "draw me", "make an image", "画像を作って", "イラスト", "アイコン", "ロゴ", "ポスター", "画像を編集/修正". Runs through Codex (billed against the ChatGPT plan) and needs no OPENAI_API_KEY.
---

# codex-imagegen

Claude Code には画像生成機能が無いので、**Codex CLI 標準の `imagegen`（`$imagegen`）スキル**に委譲して画像を生成・編集する。OpenAI 公式機能で、`codex login` 済みなら **API キー不要**（ChatGPT プラン課金）。

## 前提

- `codex` コマンドが PATH にある（`codex --version` で確認、要 v0.124.0 以上）。
- `codex login` 済み（`~/.codex/auth.json` が存在）。未ログインなら、ユーザーに `! codex login` の実行を促す。
- 生成画像はまず `~/.codex/generated_images/<session>/...` に作られる。Codex 側に「最終的な保存先パスへコピーさせる」のがポイント。

## 生成（generate）

ユーザーのプロンプトと「保存先パス」を Codex に渡して実行する。保存先が指定されなければ、作業ディレクトリ配下の `./codex-images/<連番>.png` を既定にする。

```bash
codex exec --full-auto --skip-git-repo-check \
  "Generate an image with the imagegen skill (\$imagegen). Prompt: <ここにユーザーの要望をそのまま英語/日本語で>. Save the final PNG to <絶対パスまたは相対パス>.png in the current directory. Use built-in image_gen mode (no API key)." \
  -C <出力先ディレクトリ>
```

ポイント:
- `--full-auto` で承認プロンプト無し、`--skip-git-repo-check` で git 外でも動く。
- プロンプト中の `$imagegen` はシェル変数展開を避けるため `\$imagegen` とエスケープする。
- サイズ・品質・透過などは**自然言語でプロンプトに書く**（例: "1024x1024", "transparent background", "low quality / draft" でコスト節約）。専用フラグは無い。
- `-C <dir>` で Codex の作業ディレクトリを指定すると、相対パス保存がそのディレクトリ基準になる。

## 編集（edit）

既存画像を参照させて変更する。元画像パスを `-i`（複数可・カンマ無しでスペース区切り）で添付するか、プロンプト内でパスを明示する。

```bash
codex exec --full-auto --skip-git-repo-check -i <入力画像.png> \
  "Edit the attached image with the imagegen skill (\$imagegen). Change ONLY: <変更点>. Preserve everything else exactly. Save the result to <出力先>.png." \
  -C <出力先ディレクトリ>
```

surgical edit のコツ: `change ONLY X / preserve Y exactly` の形で指示すると局所修正の精度が上がる。

## 実行後に必ずやること

1. Codex の出力ログから最終保存先パスを拾う。
2. その PNG を **`Read` ツールで開いて目視確認**し、プロンプトと一致しているかを自分でチェックしてからユーザーに提示する（「これで合ってますか？」と丸投げしない）。
3. ファイルが見当たらない場合は `~/.codex/generated_images/` 配下の最新ファイルを探してコピーする。

## コスト注意

1 回の生成で画像コストに加えて **エージェントトークンが約 30k〜40k** 消費され、Codex/ChatGPT の利用枠に計上される。低品質ドラフトを先に出して確認 → 本番、という流れが無駄が少ない。

# ComfyUI-FolderBatch (AlexDS9)

**Manager package** `alexds9-folderbatch` · [License (MIT)](LICENSE)

In the [example API prompt](examples/images.api.json), set folder to a server-side directory before submitting.

This independently maintained MIT fork of [aiai-r/ComfyUI-FolderBatch](https://github.com/aiai-r/ComfyUI-FolderBatch) uses its own node IDs, frontend extension names and HTTP routes. Search for **AlexDS9** in the node menu.

### Moving existing workflows

Export older workflows as JSON, including any examples embedded in PNG files. From this package directory run `python migrate_workflow.py original.json converted.json`. Load the new file and verify widget values before queuing. This converts matching UI nodes, nested subgraphs and API prompts and refuses to overwrite existing files. Keep the old package installed until you have converted the workflows you need.


Inspired by https://github.com/da2el-ai/D2-nodes-ComfyUI/tree/main and its design ideas.

Folder-based batch queue helpers for ComfyUI. These nodes let you queue items
from a folder one-by-one and feed them into your workflow.

---

Japanese translation below (日本語は後半に記載).

## Nodes

Folder queues scan the selected folder and its subfolders, including dot-prefixed
folders, for filename patterns such as `*.jpg`. Files in the selected folder come
first, followed by subfolders in alphabetical order. `sort_by` applies within each
folder. `Z-A` reverses the file order within each folder, including for Random.
Use a path pattern such as `./*.jpg` to scan only the selected folder.

### FolderBatch Video Queue
Queue video files from a folder, one per execution.

Inputs (required)
- folder (STRING): Folder path to scan.
- extension (STRING): Glob pattern, default `*.mp4`.
- start_at (INT): Start index (0-based).
- auto_queue (BOOLEAN): If enabled, triggers next queue automatically.
- queue_all (BOOLEAN): Queue every remaining item after the first item starts. When enabled, `auto_queue` is ignored and the browser may be closed after all items appear in ComfyUI's queue.
- sort_by (Name|Date|Random): Sorting method.
- order_by (A-Z|Z-A): File order within each folder.
- seed (INT): Reproduces the exact file order when `sort_by=Random`.
- video_limit (INT): Maximum files to queue; `0` uses every matching file.

Outputs
- video_path (STRING): Full path of the selected video.
- file_name (STRING): Selected video base name without extension.
- video_count (INT): Total matching files detected before applying `video_limit`.
- progress (FLOAT): Completion ratio from 0.0 to 1.0.
- current_index (INT): 0-based index of the selected item in queue order, matching the clamped `start_at`; `-1` when the queue is empty.

### FolderBatch Load Video Frames
Load a video and output frames as IMAGE batch, and also output the original video object.

Inputs (required)
- video_path (STRING): Full path to the video file.

Outputs
- images (IMAGE): Video frames as a batch.
- video (VIDEO): Original video input as ComfyUI VIDEO.

### FolderBatch Text Queue
Queue text from either a folder or a single file, by file or by line.

Inputs (required)
- source_mode (folder|file): Use a folder scan or a single text file.
- unit_mode (file|line): Queue per file or per line.
- folder (STRING): Folder path to scan.
- text_path (STRING): Single text file path used when `source_mode=file`.
- extension (STRING): Glob pattern, default `*.txt`.
- start_at (INT): Start index (0-based).
- auto_queue (BOOLEAN): If enabled, triggers next queue automatically.
- queue_all (BOOLEAN): Queue every remaining item after the first item starts. When enabled, `auto_queue` is ignored and the browser may be closed after all items appear in ComfyUI's queue.
- sort_by (Name|Date|Random): Sorting method.
- order_by (A-Z|Z-A): File order within each folder.
- seed (INT): Reproduces the exact file order when `sort_by=Random`.
- text_limit (INT): Maximum queued files or lines; `0` uses every matching item.
- skip_empty_lines (BOOLEAN): Skip blank lines in line mode.

Outputs
- text_path (STRING): Full path of the selected text file.
- file_name (STRING): Selected text base name without extension.
- text_count (INT): Total matching files or lines detected before applying `text_limit`.
- line_index (INT): Original 0-based line index, or `-1` in file mode.
- progress (FLOAT): Completion ratio from 0.0 to 1.0.
- current_index (INT): 0-based index of the selected item in queue order, matching the clamped `start_at`; `-1` when the queue is empty. In text line mode, this is the queue position, independent of `line_index`.

### FolderBatch Load Text
Load a text file and output its content.

Inputs (required)
- text_path (STRING): Full path to the text file.
- skip_empty_lines (BOOLEAN): Match line-mode queue behavior when reading by line.

Inputs (optional)
- line_index (INT): `-1` or unconnected for full file, otherwise the 0-based line index to load.

Outputs
- text (STRING): File content.

### FolderBatch Audio Queue
Queue audio files from a folder, one per execution.

Inputs (required)
- folder (STRING): Folder path to scan.
- extension (STRING): Glob pattern(s), default `*.mp3;*.wav;*.flac;*.m4a;*.ogg;*.aac`.
- start_at (INT): Start index (0-based).
- auto_queue (BOOLEAN): If enabled, triggers next queue automatically.
- queue_all (BOOLEAN): Queue every remaining item after the first item starts. When enabled, `auto_queue` is ignored and the browser may be closed after all items appear in ComfyUI's queue.
- sort_by (Name|Date|Random): Sorting method.
- order_by (A-Z|Z-A): File order within each folder.
- seed (INT): Reproduces the exact file order when `sort_by=Random`.
- audio_limit (INT): Maximum files to queue; `0` uses every matching file.

Outputs
- audio_path (STRING): Full path of the selected audio file.
- file_name (STRING): Selected audio base name without extension.
- audio_count (INT): Total matching files detected before applying `audio_limit`.
- progress (FLOAT): Completion ratio from 0.0 to 1.0.
- current_index (INT): 0-based index of the selected item in queue order, matching the clamped `start_at`; `-1` when the queue is empty.

### FolderBatch Load Audio
Load an audio file and output it as AUDIO plus durations.

Inputs (required)
- audio_path (STRING): Full path to the audio file.

Outputs
- audio (AUDIO): Loaded audio waveform and sample rate.
- duration_float (FLOAT): Audio duration in seconds.
- duration_int (INT): Rounded audio duration in seconds.

### FolderBatch Image Queue
Queue image files from a folder, one per execution.

When the folder and sorting inputs are already known at submission, the queue
stores the selected image path before execution. The job uses that selection
even if the folder contents change while it waits. Linked inputs that depend
on execution are resolved when the node runs.

Inputs (required)
- folder (STRING): Folder path to scan.
- extension (STRING): Glob pattern(s), default `*.png;*.jpg;*.jpeg;*.webp;*.bmp`.
- start_at (INT): Start index (0-based).
- auto_queue (BOOLEAN): If enabled, triggers next queue automatically.
- queue_all (BOOLEAN): Queue every remaining item after the first item starts. When enabled, `auto_queue` is ignored and the browser may be closed after all items appear in ComfyUI's queue.
- sort_by (Name|Date|Random): Sorting method.
- order_by (A-Z|Z-A): File order within each folder.
- seed (INT): Reproduces the exact file order when `sort_by=Random`.
- image_limit (INT): Maximum files to queue; `0` uses every matching file.

Outputs
- image_path (STRING): Full path of the selected image file.
- file_name (STRING): Selected image base name without extension.
- image_count (INT): Total matching files detected before applying `image_limit`.
- progress (FLOAT): Completion ratio from 0.0 to 1.0.
- current_index (INT): 0-based index of the selected item in queue order, matching the clamped `start_at`; `-1` when the queue is empty.

### FolderBatch Load Image
Load an image file and output it as IMAGE and MASK.

Inputs (required)
- image_path (STRING): Full path to the image file.

Outputs
- image (IMAGE): Loaded image.
- mask (MASK): Alpha-derived mask if present, otherwise empty mask.

### FolderBatch Sync Queue
Queue synchronized items across image, video, text, and audio sources.

Inputs (required)
- common_folder (STRING): Shared folder used when a per-media folder is blank.
- sync_mode (By Name|By Order): By Name matches the relative folder and basename across media sources. By Order matches by sorted index.
- missing_policy (Skip|Error|Empty): Skip incomplete sets, stop on mismatch, or output empty paths.
- start_at (INT): Start index (0-based).
- auto_queue (BOOLEAN): If enabled, triggers next queue automatically.
- queue_all (BOOLEAN): Queue every remaining item after the first item starts. When enabled, `auto_queue` is ignored and the browser may be closed after all items appear in ComfyUI's queue.
- sort_by (Name|Date|Random): Sorting method.
- order_by (A-Z|Z-A): File order within each folder.
- seed (INT): Reproduces the exact item order when `sort_by=Random`.
- item_limit (INT): Maximum synchronized items to queue; `0` uses every matching item.
- use_image / use_video / use_text / use_audio (BOOLEAN): Enable each media type.
- image_folder / video_folder / text_folder / audio_folder (STRING): Optional per-media folders.
- image_extension / video_extension / text_extension / audio_extension (STRING): Glob pattern(s) per media.
- text_unit_mode (file|line): Use one text file per item, or one text line per item.
- skip_empty_lines (BOOLEAN): Skip blank lines when `text_unit_mode` is `line`.

Outputs
- base_name (STRING): Matched basename or first available basename in order mode.
- image_path (STRING): Selected image path or empty string.
- video_path (STRING): Selected video path or empty string.
- text_path (STRING): Selected text path or empty string.
- line_index (INT): `-1` in file mode, otherwise the 0-based text line index.
- audio_path (STRING): Selected audio path or empty string.
- item_count (INT): Total synchronized items detected before applying `item_limit`.
- progress (FLOAT): Completion ratio from 0.0 to 1.0.
- current_index (INT): 0-based index of the selected item in queue order, matching the clamped `start_at`; `-1` when the queue is empty. In text line mode, this is the queue position, independent of `line_index`.

## Typical Usage

Connect `current_index` to an INT display node to see the selected item's position during execution. This also works with `queue_all`, where the `start_at` widget may advance ahead as remaining items are submitted.

To resume after cancelling a batch, clear the pending queue, set `start_at` to the desired 0-based index, and run again with `queue_all` enabled. Clearing the queue resets the submitted-item tracking and stops further submissions without changing your selected `start_at`; no browser refresh is needed. Interrupting only the running job leaves pending jobs in ComfyUI's queue, so clear those too when replacing the batch.

Video batch:
1) FolderBatch Video Queue -> video_path
2) FolderBatch Load Video Frames -> images
3) Connect images to your processing nodes

Text batch:
1) FolderBatch Text Queue -> text_path, line_index
2) FolderBatch Load Text <- text_path, line_index
3) Set `skip_empty_lines` on Load Text to match the queue when using line mode
4) Connect text to prompt/conditioning nodes

Audio batch:
1) FolderBatch Audio Queue -> audio_path
2) FolderBatch Load Audio -> audio
3) Connect audio to your processing nodes

Image batch:
1) FolderBatch Image Queue -> image_path
2) FolderBatch Load Image -> image, mask
3) Connect image to your processing nodes

Sync batch:
1) FolderBatch Sync Queue -> base_name, image_path, video_path, text_path, line_index, audio_path
2) Connect the paths you need into FolderBatch Load Image / Load Video Frames / Load Text / Load Audio
3) Process each synchronized item set

---

# ComfyUI-FolderBatch (日本語)

https://github.com/da2el-ai/D2-nodes-ComfyUI/tree/main の構想と設計を参考にしています。

ComfyUIでフォルダ内のファイルを1つずつキューに流し込むためのノード集です。

## ノード

`*.jpg` のようなファイル名パターンでは、指定フォルダとそのサブフォルダ（ドットで始まるフォルダを含む）を検索します。
指定フォルダ内のファイルが最初に並び、その後にサブフォルダが名前順で続きます。
`sort_by` は各フォルダ内に適用されます。`Z-A` は Random を含め、各フォルダ内の順序を逆にします。
指定フォルダ内だけを検索するには `./*.jpg` のようにパスを指定します。

### FolderBatch Video Queue
フォルダ内の動画を1本ずつキューに流します。

入力（必須）
- folder (STRING): 対象フォルダのパス
- extension (STRING): 拡張子のグロブ（例: `*.mp4`）
- start_at (INT): 開始インデックス（0始まり）
- auto_queue (BOOLEAN): 有効なら自動で次をキュー
- queue_all (BOOLEAN): 最初の項目の開始後、残りをすべてキューに追加します。有効時は `auto_queue` は無視され、全項目がComfyUIのキューに表示された後はブラウザを閉じられます
- sort_by (Name|Date|Random): 並び順の基準
- order_by (A-Z|Z-A): 各フォルダ内の並び順
- seed (INT): `sort_by=Random` のとき同じファイル順を再現するシード値
- video_limit (INT): キューに入れる最大ファイル数。`0` は一致する全ファイルを使用

出力
- video_path (STRING): 選択された動画のフルパス
- file_name (STRING): 選択された動画の拡張子なしファイル名
- video_count (INT): `video_limit` 適用前に検出したファイル総数
- progress (FLOAT): 0.0〜1.0の進捗率
- current_index (INT): キュー順で選択された項目の0始まりインデックス。範囲内に補正された `start_at` と同じ値で、キューが空なら `-1`。

### FolderBatch Load Video Frames
動画を読み込み、フレームをIMAGEバッチで出力し、元動画もVIDEOとして出力します。

入力（必須）
- video_path (STRING): 動画ファイルのフルパス

出力
- images (IMAGE): フレームのバッチ
- video (VIDEO): 元動画の ComfyUI VIDEO

### FolderBatch Text Queue
フォルダまたは単一txtを、ファイル単位または行単位でキューに流します。

入力（必須）
- source_mode (folder|file): フォルダ指定か単一ファイル指定か
- unit_mode (file|line): ファイル単位か行単位か
- folder (STRING): 対象フォルダのパス
- text_path (STRING): `source_mode=file` のときに使うtxtパス
- extension (STRING): 拡張子のグロブ（例: `*.txt`）
- start_at (INT): 開始インデックス（0始まり）
- auto_queue (BOOLEAN): 有効なら自動で次をキュー
- queue_all (BOOLEAN): 最初の項目の開始後、残りをすべてキューに追加します。有効時は `auto_queue` は無視され、全項目がComfyUIのキューに表示された後はブラウザを閉じられます
- sort_by (Name|Date|Random): 並び順の基準
- order_by (A-Z|Z-A): 各フォルダ内の並び順
- seed (INT): `sort_by=Random` のとき同じファイル順を再現するシード値
- text_limit (INT): キューに入れるファイルまたは行の最大数。`0` は全項目を使用
- skip_empty_lines (BOOLEAN): 行単位時に空行を飛ばすか

出力
- text_path (STRING): 選択されたテキストのフルパス
- file_name (STRING): 選択されたテキストの拡張子なしファイル名
- text_count (INT): `text_limit` 適用前に検出したファイルまたは行の総数
- line_index (INT): 元の0始まり行番号。fileモードでは `-1`
- progress (FLOAT): 0.0〜1.0の進捗率
- current_index (INT): キュー順で選択された項目の0始まりインデックス。範囲内に補正された `start_at` と同じ値で、キューが空なら `-1`。テキストの行単位モードでは `line_index` とは別のキュー位置です。

### FolderBatch Load Text
テキストファイルを読み込み、内容をSTRINGで出力します。

入力（必須）
- text_path (STRING): テキストファイルのフルパス
- skip_empty_lines (BOOLEAN): 行単位時の空行スキップ設定に合わせるか

入力（任意）
- line_index (INT): 未接続または `-1` なら全文、それ以外は対象の0始まり行番号

出力
- text (STRING): ファイル内容

### FolderBatch Audio Queue
フォルダ内の音声を1つずつキューに流します。

入力（必須）
- folder (STRING): 対象フォルダのパス
- extension (STRING): 拡張子グロブ。複数指定可。既定値 `*.mp3;*.wav;*.flac;*.m4a;*.ogg;*.aac`
- start_at (INT): 開始インデックス（0始まり）
- auto_queue (BOOLEAN): 有効なら自動で次をキュー
- queue_all (BOOLEAN): 最初の項目の開始後、残りをすべてキューに追加します。有効時は `auto_queue` は無視され、全項目がComfyUIのキューに表示された後はブラウザを閉じられます
- sort_by (Name|Date|Random): 並び順の基準
- order_by (A-Z|Z-A): 各フォルダ内の並び順
- seed (INT): `sort_by=Random` のとき同じファイル順を再現するシード値
- audio_limit (INT): キューに入れる最大ファイル数。`0` は一致する全ファイルを使用

出力
- audio_path (STRING): 選択された音声のフルパス
- file_name (STRING): 選択された音声の拡張子なしファイル名
- audio_count (INT): `audio_limit` 適用前に検出したファイル総数
- progress (FLOAT): 0.0〜1.0の進捗率
- current_index (INT): キュー順で選択された項目の0始まりインデックス。範囲内に補正された `start_at` と同じ値で、キューが空なら `-1`。

### FolderBatch Load Audio
音声ファイルを読み込み、AUDIOと長さを出力します。

入力（必須）
- audio_path (STRING): 音声ファイルのフルパス

出力
- audio (AUDIO): 読み込んだ音声データ
- duration_float (FLOAT): 音声の長さ（秒）
- duration_int (INT): 四捨五入した音声の長さ（秒）

### FolderBatch Image Queue

フォルダや並び順がキュー登録時に確定している場合は、選択した画像のパスを実行前に保存します。
ノードの実行結果に依存する入力は、実行時に解決します。

フォルダ内の画像を1つずつキューに流します。

入力（必須）
- folder (STRING): 対象フォルダのパス
- extension (STRING): 拡張子グロブ。複数指定可。既定値 `*.png;*.jpg;*.jpeg;*.webp;*.bmp`
- start_at (INT): 開始インデックス（0始まり）
- auto_queue (BOOLEAN): 有効なら自動で次をキュー
- queue_all (BOOLEAN): 最初の項目の開始後、残りをすべてキューに追加します。有効時は `auto_queue` は無視され、全項目がComfyUIのキューに表示された後はブラウザを閉じられます
- sort_by (Name|Date|Random): 並び順の基準
- order_by (A-Z|Z-A): 各フォルダ内の並び順
- seed (INT): `sort_by=Random` のとき同じファイル順を再現するシード値
- image_limit (INT): キューに入れる最大ファイル数。`0` は一致する全ファイルを使用

出力
- image_path (STRING): 選択された画像のフルパス
- file_name (STRING): 選択された画像の拡張子なしファイル名
- image_count (INT): `image_limit` 適用前に検出したファイル総数
- progress (FLOAT): 0.0〜1.0の進捗率
- current_index (INT): キュー順で選択された項目の0始まりインデックス。範囲内に補正された `start_at` と同じ値で、キューが空なら `-1`。

### FolderBatch Load Image
画像ファイルを読み込み、IMAGEとMASKで出力します。

入力（必須）
- image_path (STRING): 画像ファイルのフルパス

出力
- image (IMAGE): 読み込んだ画像
- mask (MASK): アルファ由来のマスク。なければ空マスク

### FolderBatch Sync Queue
画像・動画・テキスト・音声を同期してキューに流します。

入力（必須）
- common_folder (STRING): 個別フォルダが空のときに使う共通フォルダ
- sync_mode (By Name|By Order): By Name は各メディアの相対フォルダとベース名で照合し、By Order はソート後の位置で照合します
- missing_policy (Skip|Error|Empty): 欠損セットをスキップ、エラー停止、空パス出力
- start_at (INT): 開始インデックス（0始まり）
- auto_queue (BOOLEAN): 有効なら自動で次をキュー
- queue_all (BOOLEAN): 最初の項目の開始後、残りをすべてキューに追加します。有効時は `auto_queue` は無視され、全項目がComfyUIのキューに表示された後はブラウザを閉じられます
- sort_by (Name|Date|Random): 並び順の基準
- order_by (A-Z|Z-A): 各フォルダ内の並び順
- seed (INT): `sort_by=Random` のとき同じ項目順を再現するシード値
- item_limit (INT): キューに入れる同期項目の最大数。`0` は全項目を使用
- use_image / use_video / use_text / use_audio (BOOLEAN): 媒体ごとの使用有無
- image_folder / video_folder / text_folder / audio_folder (STRING): 媒体ごとの個別フォルダ
- image_extension / video_extension / text_extension / audio_extension (STRING): 媒体ごとの拡張子グロブ
- text_unit_mode (file|line): テキストをファイル単位で使うか、行単位で使うか
- skip_empty_lines (BOOLEAN): `text_unit_mode` が `line` のとき空行をスキップ

出力
- base_name (STRING): 一致したベース名。順番同期では最初に見つかった名前
- image_path (STRING): 対応画像のパス。なければ空文字
- video_path (STRING): 対応動画のパス。なければ空文字
- text_path (STRING): 対応テキストのパス。なければ空文字
- line_index (INT): fileモードでは `-1`、lineモードでは0始まりの行番号
- audio_path (STRING): 対応音声のパス。なければ空文字
- item_count (INT): `item_limit` 適用前に検出した同期項目の総数
- progress (FLOAT): 0.0〜1.0の進捗率
- current_index (INT): キュー順で選択された項目の0始まりインデックス。範囲内に補正された `start_at` と同じ値で、キューが空なら `-1`。テキストの行単位モードでは `line_index` とは別のキュー位置です。

## 典型的な使い方

`current_index` をINT表示ノードに接続すると、実行中に選択された項目の位置を確認できます。`queue_all` で残りの項目を追加する際に `start_at` ウィジェットが先に進んでも、この出力は各実行で選択された位置を返します。

バッチをキャンセルして再開するには、待機中のキューをクリアし、`start_at` に希望する0始まりのインデックスを設定して、`queue_all` を有効にして再実行します。キューのクリアにより追加済み項目の追跡状態がリセットされ、追加処理も停止します。選択した `start_at` は変更されず、ブラウザの再読み込みは不要です。実行中のジョブだけを中断しても待機中のジョブは残るため、バッチを置き換える場合は待機中のキューもクリアしてください。

動画バッチ:
1) FolderBatch Video Queue -> video_path
2) FolderBatch Load Video Frames -> images
3) 画像処理ノードに接続

テキストバッチ:
1) FolderBatch Text Queue -> text_path, line_index
2) FolderBatch Load Text に text_path, line_index を接続
3) lineモード時は Load Text の `skip_empty_lines` を Queue 側と合わせる
4) プロンプト/条件ノードに接続

音声バッチ:
1) FolderBatch Audio Queue -> audio_path
2) FolderBatch Load Audio -> audio
3) 音声処理ノードに接続

画像バッチ:
1) FolderBatch Image Queue -> image_path
2) FolderBatch Load Image -> image, mask
3) 画像処理ノードに接続

同期バッチ:
1) FolderBatch Sync Queue -> base_name, image_path, video_path, text_path, line_index, audio_path
2) 必要な path だけ FolderBatch Load Image / Load Video Frames / Load Text / Load Audio に接続
3) 同期された1件ずつを処理

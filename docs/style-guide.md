# Style Guide（美術與命名規範）

可依實際遊戲專案調整以下設定。

## 1. 通用原則

- 檔名使用 `snake_case`（小寫英文、數字、底線），禁止空白與特殊符號。
- 原始檔放在 `source/`，遊戲引擎實際取用的匯出檔放在 `2d/`、`3d/`、`ui/`、`audio/`。
- 若資產來源為第三方或有授權限制，請同步登記到 [licenses.md](licenses.md)。

## 2. 2D 規格

- 色彩空間：sRGB
- 檔案格式：PNG（透明背景）
- 圖層原始檔：`.aseprite` / `.psd` / `.clip` / `.kra` → 存放於 `source/art/`

## 3. 3D 規格

- 匯出格式：`.glb`（建議）或 `.fbx`
- 單位：1 unit = 1 meter
- 軸向：Y-Up（glTF 標準）
- 貼圖後綴：
  - `_albedo`（sRGB）
  - `_normal`（Non-Color / Linear）
  - `_roughness`（Non-Color / Linear）
  - `_metallic`（Non-Color / Linear）
  - `_ao`（Non-Color / Linear）
  - `_emissive`（sRGB）

## 4. 音訊規格

- `sfx/`：`.wav`（44.1kHz 或 48kHz，16-bit）
- `bgm/`：`.ogg`（建議用於迴圈音樂）或 `.wav`（母帶存放於 `source/audio/`）

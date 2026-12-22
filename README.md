# GameDev Assets

專門用於管理遊戲開發資產的私人 Repository，包含 2D、3D、UI、音效與可編輯原始檔。

## 內建完整資產包：`pixel-rpg-starter`（AI 開箱即用）

本 Repo 已內建一套完整的 **2D 俯視角復古像素風奇幻 RPG** 資產包，任何 AI 代理只要讀取 [`manifest.json`](manifest.json) 與 [`docs/AI_BUILD_GUIDE.md`](docs/AI_BUILD_GUIDE.md) 就能直接架起一款可玩的遊戲：

![Pixel RPG Starter Pack Preview](docs/asset_preview.png)

- **機器可讀索引**：[`manifest.json`](manifest.json)（精準尺寸、網格座標、碰撞屬性、動畫 FPS、音效觸發點、調色盤）
- **可直接試玩 Demo**：[`demo/index.html`](demo/index.html)（HTML5 Canvas + 音效，啟動本地伺服器即可遊玩）
- **AI 建置指南與範例 Prompt**：[`docs/AI_BUILD_GUIDE.md`](docs/AI_BUILD_GUIDE.md)
- **範例可玩地圖**：[`docs/maps/overworld_sample.json`](docs/maps/overworld_sample.json)、[`docs/maps/dungeon_sample.json`](docs/maps/dungeon_sample.json)
- **可重現生成腳本**：[`source/art/generate_assets.py`](source/art/generate_assets.py)、[`source/audio/generate_audio.py`](source/audio/generate_audio.py)

## 資料夾結構

```text
gamedev-assets/
├── 2d/                 # 2D 匯出資產
│   ├── sprites/        # 角色、道具、敵人精靈圖
│   ├── tilesets/       # 地圖磚塊集
│   ├── backgrounds/    # 背景與視差圖層
│   └── vfx/            # 2D 特效貼圖與序列幀
├── 3d/                 # 3D 匯出資產
│   ├── models/         # 匯出模型 (.glb, .fbx, .obj)
│   ├── textures/       # PBR 貼圖 (Albedo, Normal, Roughness, Metallic, AO)
│   ├── materials/      # 材質定義與 Shader 參考
│   └── animations/     # 骨架與動畫檔
├── ui/                 # 使用者介面資產
│   ├── icons/          # 圖示
│   ├── hud/            # HUD 元件、按鈕、框體
│   └── fonts/          # 字型檔
├── audio/              # 音訊匯出資產
│   ├── bgm/            # 背景音樂
│   ├── sfx/            # 音效
│   └── voice/          # 語音
├── source/             # 可編輯原始工作檔（不直接匯入遊戲引擎）
│   ├── blender/        # .blend 檔案
│   ├── art/            # .psd, .clip, .aseprite, .kra, .svg
│   └── audio/          # DAW 專案檔
└── docs/               # 規範與授權紀錄
    ├── style-guide.md  # 美術風格與命名規範
    └── licenses.md     # 外部資產與字型授權追蹤表
```

## 命名規範建議

- 全部使用小寫英文字母、數字與底線 (`snake_case`)，避免空白與中文檔名。
- 格式：`{類別}_{名稱}_{變體或狀態}_{版本/尺寸}.{ext}`
  - 範例：
    - `spr_player_idle_01.png`
    - `ts_forest_ground_32x32.png`
    - `mdl_chest_wooden_v01.glb`
    - `tex_chest_wooden_albedo.png`
    - `tex_chest_wooden_normal.png`
    - `ui_icon_potion_red.png`
    - `sfx_footstep_grass_01.wav`
    - `bgm_village_day_loop.ogg`

## Git LFS 注意事項

本 Repository 已預先設定 [.gitattributes](.gitattributes) 來使用 Git LFS 管理圖片、模型、音訊、字型與原始工作檔。

在本機第一次使用前，請先安裝並啟用 Git LFS：

```bash
git lfs install
```

（若本機尚未安裝 `git-lfs`，可透過 `brew install git-lfs` / `apt install git-lfs` / [git-lfs.com](https://git-lfs.com/) 安裝。）

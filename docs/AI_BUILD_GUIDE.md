# AI Build Guide（給 AI 直接架遊戲的指南）

這份資產包（`pixel-rpg-starter`）專為 **AI 開發者 / 程式碼代理** 設計，只要讀取根目錄的 [`manifest.json`](../manifest.json) 就能直接組裝出一款可玩的 2D 俯視角奇幻 RPG / 地城冒險遊戲。

## 1. 快速渲染設定

- **邏輯解析度**：`320 × 240`（`20 × 15` 格，每格 `16 × 16` px）
- **建議縮放倍率**：`3×`（顯示為 `960 × 720`）或整數倍縮放
- **像素銳利化（非常重要）**：
  - HTML5 Canvas: `ctx.imageSmoothingEnabled = false;`
  - CSS: `image-rendering: pixelated; image-rendering: crisp-edges;`
  - Godot 4: Default Texture Filter → `Nearest`
  - Phaser 3: `pixelArt: true, roundPixels: true`
  - Pygame: 使用 `pygame.transform.scale`（避免 `smoothscale`）

## 2. 推薦資料流與架構

1. **載入 `manifest.json`** → 取得所有圖片路徑、切割尺寸、動畫格數、音效路徑與調色盤。
2. **載入範例地圖**：
   - 村莊 / 野外：[`docs/maps/overworld_sample.json`](maps/overworld_sample.json)
   - 地城第 1 層：[`docs/maps/dungeon_sample.json`](maps/dungeon_sample.json)
   - 每張地圖都有 `ground_ascii`（搭配 `legend` 對應 `manifest.json` 裡的 tile 名稱）與 `spawns`（玩家、NPC、敵人、寶箱、傳送門）。
3. **碰撞判定**：
   - 直接查詢 `manifest.tilesets[map.tileset].tiles[tileName].solid === true`。
   - 加上 `props` 中 `solid === true` 的物件。
4. **角色與敵人動畫**：
   - `hero`：`16×16`，`row 0=下, 1=上, 2=左, 3=右`，4 格走路循環（8 FPS）。
   - `hero_attack`：`16×16`，`col 0=下, 1=上, 2=左, 3=右`，`row 0=蓄力, row 1=揮劍`（12 FPS）。
   - 敵人（`slime`, `skeleton`, `bat`, `goblin`）：皆為 4 格水平條圖，直接循環播放並套用 `suggested_stats`。
5. **UI 元件**：
   - 標題畫面背景：`2d/backgrounds/bg_title_fantasy.png`（`320×180`）
   - 血量 / 魔力：`ui/hud/ui_hearts.png`、`ui/hud/ui_mana.png`（3 格：`full, half, empty`）
   - 對話框 / 按鈕：`ui/hud/ui_panel_9slice.png`、`ui/hud/ui_button_9slice.png`（依 `slice_margins` 做 9-slice 延展）
6. **音效與 BGM 觸發**：
   - 參考 `manifest.audio.sfx[*].trigger` 與 `manifest.audio.bgm[*].scene`。
   - 瀏覽器環境記得在首次按鍵/點擊後再啟動 Web Audio / `<audio>` 播放。

## 3. 給 AI 的一鍵建置 Prompt 範例

```text
請讀取這個 repo 的 manifest.json 與 docs/maps/overworld_sample.json、dungeon_sample.json，
用 HTML5 Canvas（imageSmoothingEnabled = false, 320x240 縮放到 960x720）打造一款可玩的
2D 俯視角奇幻 RPG：
- 支援方向鍵/WASD 移動、空白鍵揮劍攻擊、E 鍵與 NPC/寶箱/告示牌互動
- 支援從村莊北邊洞穴進入地城，並能返回村莊
- 顯示血量愛心 HUD、金幣數、底部 9-slice 對話框
- 接上 audio/sfx/ 與 audio/bgm/ 的音效與背景音樂
- 標題畫面使用 2d/backgrounds/bg_title_fantasy.png
```

## 4. 重新產生或擴充資產

所有圖像與音訊皆可透過以下純 Python 腳本一鍵重建：

```bash
python3 source/art/generate_assets.py
python3 source/audio/generate_audio.py
```

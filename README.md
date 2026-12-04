# 邱彩妮 Shiny Chiu 作品集網站

線上網址：https://nice923boss.github.io/shiny-chiu/

給選角導演、經紀公司、品牌方看的線上作品集：首屏 Showreel、依需求分流（廣告演員／平面／手部模特兒）、作品篩選、相簿、個人資料與可列印的 A4 資料卡（`comp.html`）。

純靜態網站（HTML、CSS、原生 JavaScript），不需要後端，放上 GitHub Pages 即可。

這個 repository 開源給學員學習網站製作，已經藝人本人同意。程式碼用 MIT 授權；照片、影片、文字與個人資料保留一切權利，只供參考，詳見 [授權](#授權)。

---

## 給學員：這個專案怎麼運作

資料與畫面分開。內容寫在 Python 資料檔，腳本產生網站要用的檔案，瀏覽器端的 JavaScript 只負責顯示與互動。

```
_tools/catalog.py ─┐                       ┌─ assets/img/*.webp（多種寬度）
_tools/images.py  ─┼─ build_media.py ──────┼─ assets/video/*.mp4（懸停預覽短片）
原始素材資料夾     ─┘   （讀原始素材）       └─ _tools/media_manifest.json（尺寸、焦點、主色）

_tools/catalog.py ─┐
_tools/images.py  ─┼─ build_data.py ───────┬─ assets/js/data.js（全部內容資料）
media_manifest    ─┤   （組合、檢查）       └─ index.html 的分享資訊與 noscript 內容
yt.json、thumbs.json┘

assets/js/data.js ── core.js、sections.js、works.js、gallery.js、main.js ── 畫面
```

建議閱讀順序：

1. `_tools/catalog.py` 開頭的欄位說明：一支作品需要哪些資料、每個角色標籤要有來源。
2. `_tools/build_data.py`：`SITE` 是自我介紹、經歷、聯絡方式；`build()` 檢查缺漏並寫出 `data.js`。
3. `assets/js/core.js`：預載畫面、捲動、彈出視窗、YouTube 播放器這些共用元件。
4. `assets/js/sections.js`、`works.js`：分流入口、作品篩選與排序怎麼讀 `data.js`。
5. `_tools/build_media.py`：照片轉 WebP、自動找臉部焦點、剪 5 秒預覽短片、清除 EXIF。

repository 沒有附原始素材（原始照片、完整影片），所以 `build_media.py` 不能直接重跑；`build_data.py` 用 repository 內的快取資料可以直接跑。

---

## 檔案結構

```
shiny-chiu/
├─ index.html            主頁
├─ comp.html             A4 資料卡（Comp Card），瀏覽器列印用
├─ favicon.svg、og.jpg   分頁圖示、分享預覽圖（1200×630）
├─ assets/
│  ├─ css/site.css
│  ├─ js/
│  │  ├─ data.js         全部內容資料（由 _tools/build_data.py 產生，不要手改）
│  │  ├─ core.js         共用：預載畫面、游標、捲動、彈出視窗、播放器
│  │  ├─ gl.js           桌機 WebGL 圖片效果
│  │  ├─ sections.js     首屏、分流入口、精選作品、選角類型、手部模特兒
│  │  ├─ works.js        作品總表篩選、排序、作品視窗
│  │  ├─ gallery.js      相簿與燈箱
│  │  └─ main.js         關於、經歷、聯絡、頁尾
│  ├─ img/               WebP 照片（每張 2 到 4 種寬度）與影片封面
│  └─ video/             作品懸停預覽短片（靜音、5 秒內循環）與首屏影片
├─ _tools/
│  ├─ catalog.py         作品清單（一支作品一行 W(...)）
│  ├─ images.py          照片清單與說明文字
│  ├─ build_data.py      產生 data.js 與 index.html 分享資訊
│  ├─ build_media.py     從原始素材產生圖片與短片
│  ├─ media_manifest.json  圖片尺寸、焦點、主色、模糊預覽（build_media 寫出）
│  ├─ yt.json            YouTube 影片資訊快取
│  └─ thumbs.json        YouTube 封面檢查快取
├─ LICENSE
└─ _config.yml           讓 GitHub Pages 不發布 README.md 與 _tools
```

完整影片放在 YouTube，網站用 youtube-nocookie 內嵌播放；`assets/video/` 只放懸停預覽用的短片。

---

## 本機預覽

在網站資料夾開 PowerShell：

```powershell
python -m http.server 8000
```

瀏覽器開 `http://localhost:8000`。

直接雙擊 `index.html` 也能看，但 YouTube 播放器與 WebGL 效果不會啟用（瀏覽器對 `file://` 的限制），會改顯示「在 YouTube 觀看」連結。

---

## 修改內容

所有文字與作品資料都在 `_tools/` 的三個 Python 檔，改完執行 `build_data.py` 重新產生 `assets/js/data.js` 與 `index.html` 的分享資訊。

| 想改的東西 | 檔案 | 位置 |
|-----------|------|------|
| 自我介紹、經歷時間軸、技能、聯絡方式 | `_tools/build_data.py` | `SITE` |
| 隱藏體重與三圍 | `_tools/build_data.py` | `SITE["profile"]["showBody"]` 改 `False` |
| 網站網址 | `_tools/build_data.py` | `SITE["url"]` |
| 首屏、資料卡、關於區用哪張照片 | `_tools/build_data.py` | `SITE["picks"]` |
| 經紀人資訊 | `_tools/build_data.py` | `SITE["contact"]["agent"]` 填 `{"name": ..., "email": ..., "phone": ...}` |
| 新增、修改作品 | `_tools/catalog.py` | `W(...)` 一行一支，欄位說明在檔案開頭 |
| 精選作品順序 | `_tools/catalog.py` | 各作品的 `feat=`（1 排第一，0 不列入） |
| 懸停預覽片段秒數 | `_tools/catalog.py` | `CLIP` |
| 照片清單與說明文字 | `_tools/images.py` | `IMAGES` |

改完執行：

```powershell
python _tools\build_data.py
```

終端機會列出作品數、沒有年份的作品、待確認項目（`check=` 的內容只印在終端機，不會出現在網站）與錯誤。看到 `PROBLEMS:` 要先處理。

### 新增 YouTube 作品

`_tools/yt.json` 是 YouTube 影片資訊快取（上傳日、長度、頻道、觀看數）。新影片不在快取裡時，`build_data.py` 會在 `PROBLEMS:` 列出 `not in yt.json`。用 yt-dlp 查資訊（只讀資料，不下載影片）：

```powershell
yt-dlp --skip-download --print "%(upload_date)s|%(duration)s|%(channel)s|%(title)s|%(view_count)s" "https://youtu.be/影片ID"
```

照既有格式加到 `yt.json` 的 `meta`：`"影片ID": {"date": "20260101", "dur": "30", "channel": "...", "title": "...", "views": "123"}`，再跑一次 `build_data.py`。

影片封面圖預設用快取的檢查結果，要重新檢查 YouTube 封面是否存在：`python _tools\build_data.py --recheck`。

### 新增照片或預覽短片

`_tools/build_media.py` 從原始素材資料夾產生網站用的圖片與短片，不會改動原始檔。原始素材資料夾預設是 `catalog.py` 的 `SRC_ROOT`，可以用環境變數 `SHINY_SRC_ROOT` 指到自己的資料夾：

```powershell
$env:SHINY_SRC_ROOT = "D:\我的素材"
```

```powershell
python _tools\build_media.py images --only 照片代號
```

```powershell
python _tools\build_media.py clips --only 作品代號 --force
```

其他指令：`hero`（首屏影片）、`og`（分享預覽圖）、`favicon`、`all`（以上全部）、`reel-sheet`（原始影片的分鏡聯絡表，寫到 `_tools/_sheets/`，不上傳）。寫出的圖片會清除 EXIF 與 GPS 資訊。產完記得再跑 `build_data.py`。

需要：Python 3、ffmpeg 與 ffprobe（在 PATH 中）、`opencv-python`、`numpy`、`pillow`、`pillow-heif`、`fonttools`；`reel-sheet` 另需 `scenedetect`。`og` 與 `favicon` 用 Windows 字型（微軟正黑體、Bodoni、Noto Serif／Sans TC），路徑寫在 `build_media.py`，其他系統要改成自己的字型檔。

---

## 部署到 GitHub Pages

1. 在 GitHub 建一個 **Public** repository，不要勾選建立 README。
2. 在網站資料夾執行（網頁拖拉上傳一次最多 100 個檔案，本站約 750 個，建議用 git 或 GitHub Desktop）：

   ```powershell
   git init -b main
   ```

   ```powershell
   git add .
   ```

   ```powershell
   git commit -m "feat: 作品集網站第一版"
   ```

   ```powershell
   git remote add origin https://github.com/帳號/repository名稱.git
   ```

   ```powershell
   git push -u origin main
   ```

3. repository 頁面 → Settings → Pages → Build and deployment：Source 選 **Deploy from a branch**，Branch 選 `main`、資料夾 `/ (root)`，按 Save。
4. 約 1 到 2 分鐘後，網址出現在同一頁：`https://帳號.github.io/repository名稱/`。
5. 把網址填進 `SITE["url"]`，跑 `python _tools\build_data.py`，再 commit、push 一次。分享到 LINE／Facebook 的預覽圖要這一步才抓得到。

說明：

- 不要加 `.nojekyll`：GitHub Pages 的 Jekyll 會依 `_config.yml` 略過 `README.md`，`_tools` 這類底線開頭的資料夾也不會發布到網站（repository 裡看得到，網址打不開）。
- 單一檔案上限 100 MB、整站建議 1 GB 內；目前整站約 53 MB，最大的檔案是首屏影片 4.5 MB。
- `.gitignore` 排除內部待辦清單與原始素材的聯絡表。

---

## 驗證範圍（2026-12-04）

已檢查：

- 桌機寬度（約 1000px）：首屏影片、分流入口、Showreel、精選作品橫向捲動、品牌牆、選角類型、手部模特兒、作品總表篩選與排序、作品視窗（上一件、下一件、Esc 關閉）、相簿篩選與燈箱（方向鍵、Esc、焦點回到原位）、關於、經歷、聯絡、頁尾。瀏覽器 console 無錯誤。
- 手機寬度（375px 模擬）：每個區塊、底部快捷列 6 個項目、精選作品原生橫向滑動、作品視窗開關後捲動位置保留、全頁元素無超出畫面寬度。console 無錯誤。
- 資料卡 `comp.html`：螢幕版面、文字無溢出。
- 網站發布的檔案中沒有私人通訊帳號、電話與本機路徑；圖片無 EXIF 與 GPS。

未驗證：

- 實體 iPhone 與 Android 手機（觸控是模擬點擊）。
- 資料卡實際列印（列印時需勾選「背景圖形」，紙張 A4、邊界無）。
- 直接雙擊開啟 `index.html` 的備援畫面。

---

## 授權

- **程式碼**：MIT License，可自由學習、修改、用在自己的網站。
- **內容**：照片、影片、自我介紹、經歷、作品資料、身形資料與聯絡方式，著作權與肖像權屬邱彩妮 Shiny Chiu 及各作品權利人，保留一切權利。只供學習參考，不得重製、改作、散布，也不得用於其他網站、作品集範本、AI 訓練資料或商業用途。學員練習時請換成自己的素材。

完整條文見 [LICENSE](LICENSE)。網站製作：黃政文。

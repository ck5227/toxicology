# 臨床毒物學精要 ToxWeb

急診臨床毒物學快速參考。作者：潘麒亘 醫師（中國醫藥大學附設醫院 急診部｜毒物及急診專科醫師）。

網站：https://ck5227.github.io/toxicology/

## 檔案結構

```
.
├── index.html        首頁（中毒症候群、各類中毒卡片、搜尋）
├── <毒物>/index.html  各中毒專頁（acetaminophen、organophosphate、digoxin、methanol… 共 25 頁）
├── toxidrome/        Toxidrome 互動式鑑別與教學工具
├── antidote/         解毒劑 CDSS 決策副駕（體重劑量試算、間隙、EXTRIP 透析門檻、儲備網調度條件）
├── referral/         外院轉診預警檢核表（NP 前哨，SBAR 預警）
├── sop/              三階協同翻轉學習標準作業指引
├── teach/            12 套一分鐘翻轉教學檢核卡（由 tools/build_teach.py 產生，勿直接手改）
├── assets/           style.css（預先編譯的 Tailwind）、input.css
├── tools/
│   ├── build_teach.py  從各專頁「重點摘要」產生 teach/index.html
│   └── ebm_check.py    實證醫學自動檢查（PubMed 新文獻＋網站自我檢查）
├── template.html     新增專頁用的模板
├── 404.html          找不到頁面
├── robots.txt
├── sitemap.xml
└── .nojekyll         關閉 GitHub Pages 的 Jekyll 處理（勿刪）
```

全國解毒劑儲備網為衛福部官方網站（https://www.pcc-vghtpe.tw/stocking/），首頁直接外連，不在本站內。

## 內容原則

- **來源正確才寫**：劑量與處置只引用可查證的來源（AHA 2025、EXTRIP、CTRC、Micromedex、衛福部解毒劑儲備網等），並在各頁「參考與說明」附上網址。
- **有爭議就保留爭議**：不把有爭議的主題寫死成單一門檻。
- **不刪原有資料**：舊寫法被取代時，保留一行「本頁舊版寫法」說明。
- **零資料外傳**：所有試算與判讀都在瀏覽器本機完成，不傳送、不儲存任何病人資料。

## 修改內容後要做的事

1. 改了專頁的「重點摘要」→ 重新產生檢核卡：

   ```sh
   python tools/build_teach.py
   ```

2. 改了臨床內容 → 同時更新該頁可見的「頁面最後更新」日期與 JSON-LD 的 `dateModified`（teach 的日期在 `tools/build_teach.py` 模板內），並更新 `sitemap.xml` 的 `lastmod`。

3. 新增或變更 Tailwind class → 在專案根目錄重新編譯並提交 CSS（所有頁面共用，不使用 CDN）：

   ```sh
   npx --yes tailwindcss@3.4.17 -i ./assets/input.css -o ./assets/style.css --content "./*.html,./*/index.html" --minify
   ```

   `antidote/` 與 `toxidrome/` 的 `style.css` 連結刻意放在 `</head>` 之前（自訂樣式之後），請勿移動。

4. 上線前跑網站自我檢查（應為 0 項）：

   ```sh
   python -c "import sys; sys.path.insert(0,'tools'); import ebm_check as e; print(e.site_checks())"
   ```

## 實證醫學自動檢查

`tools/ebm_check.py` 每週一由排程執行：搜尋 PubMed 新收錄的指引、共識、系統性回顧與隨機試驗，並檢查網站是否出現已淘汰的寫法、失效連結、日期不一致、檢核卡未同步。報告輸出到 `Documents/ToxWeb-EBM/`，**只產生報告，不會自動修改網站**。

## 解毒劑 CDSS 快捷鍵

- `Alt + O`：複製 HIS 醫藥囑套裝
- `Alt + S`：複製 SBAR 會診摘要
- `Alt + E`：展開／收合實證說明
- `Alt + 1–6`：切換毒物（甲醇、氰化物、變性血紅素、毛地黃、有機磷、乙醯胺酚）

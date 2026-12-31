# EJ Huang · Senior Embedded Platform Firmware Engineer

[繁體中文 PDF](EJ_Huang_Platform_Firmware_zh-TW.pdf) · [English PDF](EJ_Huang_Platform_Firmware_en.pdf)

本目錄為獨立的雙語兩頁 A4 履歷，依據 `crazylittleJ/personal_resume` 的 `d7bf953` 版本整理。根目錄的完整履歷及 GitHub Pages 維持原樣。兩套資料各自維護，異動職歷時請同步核對。

## 編輯與重建

1. 在本目錄編輯 `resume.json`、`resume.zh-TW.json`。姓名、電話、電子郵件及獎項連結由英文檔共用。`emphasis` 控制工作描述中的粗體片語。`styles.css` 控制列印及手機排版。
2. 執行 `python3 build.py` 可只重建網頁。以瀏覽器開啟 `index.html` 或 `zh-TW.html` 即可離線檢視與切換語言。
3. 重建 PDF 需 Python、Pango、Liberation Sans 與 Noto Sans CJK TC 字型。已在 Linux、Python 3.12 驗證。Debian / Ubuntu 可先安裝 `libpango-1.0-0 libpangoft2-1.0-0 fonts-liberation fonts-noto-cjk python3-venv`。macOS 可用 Homebrew 安裝 `pango`，並在字體簿安裝上述字型。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py --pdf
```

建置腳本會檢查雙語職歷順序、項目數量、A4 尺寸、頁數、頁尾空間、職稱、日期、技術關鍵字和連結。兩份 PDF 皆通過檢查後才會寫入。若調整字型、內容或分頁，請一併檢視輸出的四頁。第一頁放前三段職歷，其餘職歷、學歷與訓練放第二頁，分段邏輯位於 `build.py` 的 `render()`。

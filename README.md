# EJ Huang | 雙語履歷

| 語言 | 網頁 | PDF |
| --- | --- | --- |
| English | [Resume](https://crazylittlej.github.io/personal_resume/) | [English PDF](https://crazylittlej.github.io/personal_resume/EJ_Huang_Resume.pdf) |
| 繁體中文 | [履歷](https://crazylittlej.github.io/personal_resume/zh-TW.html) | [中文版 PDF](https://crazylittlej.github.io/personal_resume/EJ_Huang_Resume_zh-TW.pdf) |

直接開啟 `index.html` 或 `zh-TW.html` 即可瀏覽。頁首可切換語言，兩頁都提供兩份 PDF。啟用 JavaScript 時，切換語言會保留目前閱讀的章節或工作經歷。

## 更新履歷

1. 同步編輯 `resume.json`（英文）和 `resume.zh-TW.json`（繁體中文）。姓名、電子郵件及電話由英文檔共用。章節標題、頁尾的履歷更新月份與版型在 `build.py`，畫面及列印樣式在 `styles.css`。
2. 執行 `python3 build.py` 檢查雙語資料筆數和外部連結，並重新產生兩個靜態 HTML 檔案。另請逐段核對譯文、日期與數字。
3. 用瀏覽器分別開啟兩個頁面，選 A4、關閉瀏覽器頁首與頁尾，另存 PDF 至表列檔名。也可以使用下方指令一次產生兩頁 HTML 及兩份 PDF。請先安裝繁體中文字型，例如 Noto Sans CJK TC。
4. 檢查兩份 PDF 的字型、連結和分頁。工作經歷增刪或長度變動時，請一併確認 `styles.css` 中的 `break-before` 設定。不同瀏覽器與字型可能影響分頁。
5. 將資料、HTML 與 PDF 一起提交至 `main`。GitHub Pages 從儲存庫根目錄發佈靜態檔案。

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 build.py --pdf
```

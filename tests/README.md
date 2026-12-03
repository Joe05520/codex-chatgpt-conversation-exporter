# Browser regression fixture

從 repository 根目錄執行 `python3 -m http.server 8871 --bind 127.0.0.1`，在 Chrome 開啟 `http://127.0.0.1:8871/tests/table-image.html?id=test`。

此頁使用測試用 chrome API shim，在同一頁顯示匯出結果，不需要安裝擴充功能。它不代表真實網站權限或 Safari 整合已測試。

1. 執行擷取。故意設定為無法讀取的內容圖片應是第 1 則、第 1 張，並阻止預覽。引用來源的網站小圖示不計入圖片。
2. 勾選略過失敗圖片後點預覽。預覽應保留 `example.invalid` 引用標籤與內容圖片的缺圖標記。
3. 兩個表格須在正文左右邊界內，長檔名可換行；A4 列印亦須符合。
4. JSON 應有 warnings，Markdown 應有提醒與標記。

使用合成資料，沒有私人對話或附件。

背景圖片來源、請求選項、回應格式與大小限制可執行 `node tests/background-image.cjs` 驗證。

## Additional formats and ASM line preservation

Serve the repository locally, open `tests/export-formats.html?id=test`, then click 擷取程式碼範例. This runs the real content extraction and preview code against a synthetic conversation. The cases cover RISC-V and MIPS assembly, Python, Verilog, C, C++, Shell and Makefile. They exercise CSS line wrappers, blank lines, `br` separators, tabs, trailing whitespace, and a C++ raw literal containing three backticks. The fixture also includes equations, a table, and a diagram.

Download HTML, TXT, and DOCX using the format selector. Place copies named `ASM-export.html`, `ASM-export.txt`, and `ASM-export.docx` in a local QA folder. Add `ASM-export.md` and `ASM-export.json` from the Markdown and JSON buttons to check those formats too. Run `python3 tests/export-artifact-check.py /absolute/path/to/qa-folder`.

Save the browser preview as a PDF. The long assembly block should span multiple pages with the comments `LINE-001` through `LINE-065` in order and exactly once each. Open the standalone HTML and render the DOCX to inspect layout. Keep font configuration local to QA when a headless office renderer cannot discover installed CJK fonts.

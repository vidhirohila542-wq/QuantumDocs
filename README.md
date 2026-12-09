# PDF Insight Pro
Dark neon-gradient Flask PDF analysis dashboard.

## Run on Windows
1. Extract the ZIP and open the folder in VS Code.
2. Open Terminal and run:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
3. Open http://127.0.0.1:5000

## Render
Build command: `pip install -r requirements.txt`
Start command: `gunicorn app:app`

## Features
Drag-and-drop PDF upload (20 MB), text extraction, multi-paragraph extractive overview, page-range summaries, key takeaways, frequent-topic signals, page text-volume chart and keyword constellation.

## Limitations
This is a self-contained extractive prototype, not a connected generative AI model. It selects and organizes sentences from the PDF; it may omit context and does not create new explanations beyond the source. Topic signals use word frequency and the concept map is a visual keyword cluster, not a semantic knowledge graph. Scanned PDFs need OCR, which is not included. Complex tables, equations and multi-column layouts may extract imperfectly. Uploaded files are processed in memory and not saved.

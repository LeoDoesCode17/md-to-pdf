```bash
# Dependencies setup in Debian Linux
python3 -m venv .venv
source .venv/bin/activate
pip install markdown-it-py playwright
playwright install chromium

# Run guide
python input.md output.pdf
# NB: input.md must exists in the same directory as the convert.py
```
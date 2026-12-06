# Markdown to PDF Converter

A small Python tool that converts a Markdown file into a styled A4 PDF. It renders the Markdown to HTML, then prints the page to PDF with headless Chromium (Playwright).

## Features

- CommonMark Markdown with tables and inline HTML
- LaTeX math via [KaTeX](https://katex.org/) (`$inline$` and `$$block$$`)
- Diagrams via [Mermaid](https://mermaid.js.org/) (fenced ```` ```mermaid ```` code blocks)
- Clean default styling for code blocks, tables, and body text
- A4 output with 20 mm margins

## Requirements

- Python 3.9+
- Internet access at conversion time (KaTeX and Mermaid are loaded from the jsDelivr CDN)

## Setup (Debian Linux)

```bash
# Dependencies setup in Debian Linux
python3 -m venv .venv
source .venv/bin/activate
pip install markdown-it-py playwright
playwright install chromium
```

If Chromium fails to launch because of missing system libraries, install them with:

```bash
playwright install-deps chromium
```

## Usage

```bash
python convert.py input.md output.pdf
```

> **Note:** `input.md` must exist in the same directory as `convert.py`.

If you omit the arguments, the script defaults to `input.md` as the input and `output.pdf` as the output.

## Example

Create an `input.md`:

````markdown
# Demo

Inline math: $E = mc^2$

$$
\int_0^1 x^2 \, dx = \frac{1}{3}
$$

| Name  | Value |
|-------|-------|
| Alpha | 1     |
| Beta  | 2     |

```mermaid
graph TD
  A[Markdown] --> B[HTML]
  B --> C[PDF]
```
````

Then run:

```bash
python convert.py input.md output.pdf
```

## How it works

1. Math blocks (`$...$`, `$$...$$`) are replaced with placeholders so the Markdown parser doesn't mangle underscores and backslashes.
2. Markdown is converted to HTML with `markdown-it-py`.
3. Math is restored (HTML-escaped) and Mermaid code blocks become `<div class="mermaid">` elements.
4. The HTML is loaded in headless Chromium, where KaTeX and Mermaid render the math and diagrams.
5. Chromium prints the page to PDF.

## Troubleshooting

| Problem | Likely cause / fix |
|---------|--------------------|
| `Timeout` waiting for `renderComplete` | CDN unreachable. Check your internet connection or proxy. |
| `KaTeX failed to load` / `Mermaid failed to load` warning | Same as above; the PDF is still generated, but without math or diagrams. |
| `FileNotFoundError: input.md` | Run the command from the directory that contains `input.md`, or pass the correct path. |
| Chromium fails to start | Run `playwright install-deps chromium`. |
| Math looks wrong | Make sure `$` is used only for math; escape literal dollar signs as `\$`. |

## Offline use

To run without internet, download the KaTeX and Mermaid files, then point the `<link>` and `<script>` tags in `convert.py` to the local copies (for example, `file://` paths).
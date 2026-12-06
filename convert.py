import html
import re
import sys
from pathlib import Path
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright


def convert_md_to_pdf(input_path: str, output_path: str) -> None:
    md_text = Path(input_path).read_text(encoding="utf-8")

    # 1. Protect LaTeX math blocks from Markdown parser mangling underscores/backslashes
    math_blocks = []

    def save_math(match):
        math_blocks.append(match.group(0))
        return f"@@MATH_{len(math_blocks) - 1}@@"

    md_protected = re.sub(
        r"(\$\$.*?\$\$|\$[^\$\n]+?\$)", save_math, md_text, flags=re.DOTALL
    )

    # 2. Convert Markdown to HTML
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    html_body = md.render(md_protected)

    # 3. Restore math blocks (escaped so characters like < and & stay valid HTML)
    for i, block in enumerate(math_blocks):
        html_body = html_body.replace(f"@@MATH_{i}@@", html.escape(block, quote=False))

    # 4. Convert Mermaid code blocks into <div class="mermaid">
    #    (content stays HTML-escaped; Mermaid decodes entities itself)
    def replace_mermaid(match):
        return f'<div class="mermaid">{match.group(1)}</div>'

    html_body = re.sub(
        r'<pre><code class="language-mermaid">(.*?)</code></pre>',
        replace_mermaid,
        html_body,
        flags=re.DOTALL,
    )

    # 5. Build full HTML document with KaTeX and Mermaid
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8">
      <!-- KaTeX for Math -->
      <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
      <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
      <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>

      <!-- Mermaid for Diagrams -->
      <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>

      <style>
        body {{
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          line-height: 1.6;
          max-width: 800px;
          margin: 0 auto;
          padding: 2rem;
          color: #222;
        }}
        pre {{
          background: #f6f8fa;
          padding: 12px;
          border-radius: 6px;
          overflow-x: auto;
        }}
        code {{
          font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
          background: #f6f8fa;
          padding: 2px 4px;
          border-radius: 4px;
        }}
        pre code {{
          background: none;
          padding: 0;
        }}
        table {{
          border-collapse: collapse;
          width: 100%;
          margin: 1rem 0;
        }}
        th, td {{
          border: 1px solid #ddd;
          padding: 8px;
          text-align: left;
        }}
        th {{
          background-color: #f6f8fa;
        }}
        .mermaid {{
          display: flex;
          justify-content: center;
          margin: 1.5rem 0;
        }}
      </style>
    </head>
    <body>
      {html_body}
      <script>
        window.renderComplete = false;
        window.renderErrors = [];

        document.addEventListener("DOMContentLoaded", async () => {{
          try {{
            if (typeof renderMathInElement === "function") {{
              renderMathInElement(document.body, {{
                delimiters: [
                  {{ left: '$$', right: '$$', display: true }},
                  {{ left: '$', right: '$', display: false }}
                ],
                throwOnError: false
              }});
            }} else {{
              window.renderErrors.push("KaTeX failed to load");
            }}
          }} catch (e) {{
            window.renderErrors.push("KaTeX: " + e);
          }}

          try {{
            if (typeof mermaid !== "undefined") {{
              mermaid.initialize({{ startOnLoad: false, theme: 'default' }});
              await mermaid.run({{ querySelector: '.mermaid' }});
            }} else if (document.querySelector('.mermaid')) {{
              window.renderErrors.push("Mermaid failed to load");
            }}
          }} catch (e) {{
            window.renderErrors.push("Mermaid: " + e);
          }}

          try {{
            await document.fonts.ready;
          }} catch (e) {{}}

          window.renderComplete = true;
        }});
      </script>
    </body>
    </html>
    """

    # 6. Render PDF via Playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(full_html, wait_until="networkidle")
        page.wait_for_function("window.renderComplete === true", timeout=60000)

        errors = page.evaluate("window.renderErrors")
        for err in errors:
            print(f"Warning: {err}", file=sys.stderr)

        page.pdf(
            path=output_path,
            format="A4",
            print_background=True,
            margin={
                "top": "20mm",
                "right": "20mm",
                "bottom": "20mm",
                "left": "20mm",
            },
        )
        browser.close()
        print(f"Successfully generated: {output_path}")


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else "input.md"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.pdf"
    convert_md_to_pdf(input_file, output_file)
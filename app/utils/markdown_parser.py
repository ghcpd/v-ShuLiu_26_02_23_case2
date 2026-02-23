import re

# Minimal markdown renderer — we might want to use a library instead
# but this works for basic articles


def render_markdown(text):
    """Very basic markdown to HTML conversion."""
    if not text:
        return ""

    lines = text.split('\n')
    html_lines = []
    in_code_block = False

    for line in lines:
        if line.startswith('```'):
            in_code_block = not in_code_block
            if in_code_block:
                html_lines.append('<pre><code>')
            else:
                html_lines.append('</code></pre>')
            continue

        if in_code_block:
            html_lines.append(line)
            continue

        # headers
        if line.startswith('### '):
            html_lines.append(f'<h3>{line[4:]}</h3>')
        elif line.startswith('## '):
            html_lines.append(f'<h2>{line[3:]}</h2>')
        elif line.startswith('# '):
            html_lines.append(f'<h1>{line[2:]}</h1>')
        else:
            # bold and italic (basic)
            line = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
            line = re.sub(r'\*(.+?)\*', r'<em>\1</em>', line)
            html_lines.append(f'<p>{line}</p>' if line.strip() else '<br>')

    return '\n'.join(html_lines)


# NOTE: @maria suggested we use the `markdown` or `mistune` library
# instead of rolling our own. See issue #5.
# For now this covers the basics our team needs.

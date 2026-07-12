#!/usr/bin/env python3
"""Convert markdown docs to styled standalone HTML files."""

import re
from pathlib import Path

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
  --primary: {primary};
  --primary-dark: {primary_dark};
  --primary-light: {primary_light};
  --accent: {accent};
  --bg: #f1f5f9;
  --surface: #ffffff;
  --text: #0f172a;
  --text-muted: #64748b;
  --border: #e2e8f0;
  --code-bg: #1e293b;
  --success: #10b981;
  --warning: #f59e0b;
  --danger: #ef4444;
  --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.08), 0 2px 4px -2px rgb(0 0 0 / 0.06);
  --shadow-lg: 0 20px 25px -5px rgb(0 0 0 / 0.08), 0 8px 10px -6px rgb(0 0 0 / 0.06);
  --radius: 12px;
}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}

html {{
  scroll-behavior: smooth;
  font-size: 16px;
}}

body {{
  font-family: 'IBM Plex Sans Arabic', 'Segoe UI', Tahoma, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.8;
  direction: rtl;
}}

/* Cover */
.cover {{
  background: linear-gradient(135deg, var(--primary-dark) 0%, var(--primary) 50%, var(--accent) 100%);
  color: white;
  padding: 4rem 2rem;
  text-align: center;
  position: relative;
  overflow: hidden;
}}

.cover::before {{
  content: '';
  position: absolute;
  inset: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}}

.cover-content {{
  position: relative;
  z-index: 1;
  max-width: 800px;
  margin: 0 auto;
}}

.cover .badge {{
  display: inline-block;
  background: rgba(255,255,255,0.2);
  backdrop-filter: blur(8px);
  padding: 0.4rem 1.2rem;
  border-radius: 50px;
  font-size: 0.85rem;
  margin-bottom: 1.5rem;
  border: 1px solid rgba(255,255,255,0.3);
}}

.cover h1 {{
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 0.75rem;
  line-height: 1.3;
}}

.cover .subtitle {{
  font-size: 1.2rem;
  opacity: 0.9;
  margin-bottom: 2rem;
}}

.cover .meta {{
  display: flex;
  justify-content: center;
  gap: 2rem;
  flex-wrap: wrap;
  font-size: 0.9rem;
  opacity: 0.85;
}}

.cover .meta span {{
  display: flex;
  align-items: center;
  gap: 0.4rem;
}}

/* Layout */
.container {{
  max-width: 960px;
  margin: 0 auto;
  padding: 2rem 1.5rem 4rem;
}}

/* TOC */
.toc {{
  background: var(--surface);
  border-radius: var(--radius);
  padding: 1.5rem 2rem;
  margin: -2rem auto 2rem;
  max-width: 960px;
  position: relative;
  z-index: 2;
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--border);
}}

.toc h2 {{
  font-size: 1.1rem;
  color: var(--primary);
  margin-bottom: 1rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid var(--primary-light);
}}

.toc ol {{
  columns: 2;
  column-gap: 2rem;
  padding-right: 1.2rem;
}}

.toc li {{
  margin-bottom: 0.4rem;
  break-inside: avoid;
}}

.toc a {{
  color: var(--text);
  text-decoration: none;
  font-size: 0.92rem;
  transition: color 0.2s;
}}

.toc a:hover {{
  color: var(--primary);
}}

/* Sections */
.section {{
  background: var(--surface);
  border-radius: var(--radius);
  padding: 2rem 2.5rem;
  margin-bottom: 1.5rem;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
}}

.section h2 {{
  font-size: 1.5rem;
  color: var(--primary);
  margin-bottom: 1.25rem;
  padding-bottom: 0.75rem;
  border-bottom: 3px solid var(--primary-light);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}}

.section h2 .num {{
  background: var(--primary);
  color: white;
  width: 2rem;
  height: 2rem;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  flex-shrink: 0;
}}

.section h3 {{
  font-size: 1.15rem;
  color: var(--text);
  margin: 1.5rem 0 0.75rem;
  font-weight: 600;
}}

.section h4 {{
  font-size: 1rem;
  color: var(--primary-dark);
  margin: 1.25rem 0 0.5rem;
  font-weight: 600;
}}

.section p {{
  margin-bottom: 0.75rem;
  color: var(--text);
}}

.section ul, .section ol {{
  margin: 0.5rem 0 1rem 0;
  padding-right: 1.5rem;
}}

.section li {{
  margin-bottom: 0.35rem;
}}

.section strong {{
  color: var(--primary-dark);
  font-weight: 600;
}}

/* Tables */
.table-wrap {{
  overflow-x: auto;
  margin: 1rem 0 1.5rem;
  border-radius: 8px;
  border: 1px solid var(--border);
}}

table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}}

thead {{
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: white;
}}

th {{
  padding: 0.85rem 1rem;
  text-align: right;
  font-weight: 600;
  white-space: nowrap;
}}

td {{
  padding: 0.75rem 1rem;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}}

tbody tr:hover {{
  background: #f8fafc;
}}

tbody tr:last-child td {{
  border-bottom: none;
}}

/* Code / Diagrams */
pre {{
  background: var(--code-bg);
  color: #e2e8f0;
  padding: 1.25rem 1.5rem;
  border-radius: 8px;
  overflow-x: auto;
  margin: 1rem 0 1.5rem;
  font-family: 'JetBrains Mono', 'Courier New', monospace;
  font-size: 0.78rem;
  line-height: 1.6;
  direction: ltr;
  text-align: left;
  border: 1px solid #334155;
}}

code {{
  font-family: 'JetBrains Mono', monospace;
  background: #f1f5f9;
  color: var(--primary-dark);
  padding: 0.15rem 0.4rem;
  border-radius: 4px;
  font-size: 0.85em;
  direction: ltr;
  display: inline-block;
}}

pre code {{
  background: none;
  color: inherit;
  padding: 0;
}}

/* Blockquote */
blockquote {{
  background: linear-gradient(135deg, #fef3c7 0%, #fffbeb 100%);
  border-right: 4px solid var(--warning);
  padding: 1rem 1.25rem;
  margin: 1rem 0;
  border-radius: 0 8px 8px 0;
  color: #92400e;
}}

blockquote strong {{
  color: #78350f;
}}

/* Cards */
.cards {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1rem;
  margin: 1rem 0;
}}

.card {{
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.25rem;
  transition: transform 0.2s, box-shadow 0.2s;
}}

.card:hover {{
  transform: translateY(-2px);
  box-shadow: var(--shadow);
}}

.card h4 {{
  color: var(--primary);
  margin: 0 0 0.5rem;
  font-size: 0.95rem;
}}

.card p, .card li {{
  font-size: 0.88rem;
  color: var(--text-muted);
}}

/* Feature boxes */
.feature-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin: 1rem 0;
}}

.feature-box {{
  padding: 1.25rem;
  border-radius: 10px;
}}

.feature-box.yes {{
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
}}

.feature-box.no {{
  background: #fef2f2;
  border: 1px solid #fecaca;
}}

.feature-box h4 {{
  margin-bottom: 0.75rem;
  font-size: 0.95rem;
}}

.feature-box.yes h4 {{ color: #047857; }}
.feature-box.no h4 {{ color: #b91c1c; }}

.feature-box ul {{
  padding-right: 1.2rem;
  font-size: 0.9rem;
}}

/* Timeline */
.timeline {{
  position: relative;
  margin: 1.5rem 0;
  padding-right: 2rem;
}}

.timeline::before {{
  content: '';
  position: absolute;
  right: 0.6rem;
  top: 0;
  bottom: 0;
  width: 3px;
  background: linear-gradient(to bottom, var(--primary), var(--accent));
  border-radius: 3px;
}}

.timeline-item {{
  position: relative;
  margin-bottom: 1.5rem;
  padding-right: 1.5rem;
}}

.timeline-item::before {{
  content: '';
  position: absolute;
  right: -1.65rem;
  top: 0.4rem;
  width: 14px;
  height: 14px;
  background: var(--primary);
  border: 3px solid white;
  border-radius: 50%;
  box-shadow: 0 0 0 2px var(--primary-light);
}}

.timeline-item h4 {{
  color: var(--primary);
  margin-bottom: 0.5rem;
}}

/* Wireframe */
.wireframe {{
  background: #1e293b;
  color: #94a3b8;
  padding: 1.5rem;
  border-radius: 10px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  line-height: 1.5;
  overflow-x: auto;
  direction: ltr;
  text-align: left;
  margin: 1rem 0;
  border: 2px solid #334155;
}}

/* Color swatches */
.colors {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 0.75rem;
  margin: 1rem 0;
}}

.color-item {{
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: #f8fafc;
  border-radius: 8px;
  border: 1px solid var(--border);
}}

.swatch {{
  width: 40px;
  height: 40px;
  border-radius: 8px;
  flex-shrink: 0;
  border: 2px solid rgba(0,0,0,0.1);
}}

/* Steps */
.steps {{
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  margin: 1.5rem 0;
  padding: 1.5rem;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 12px;
  border: 1px solid #bae6fd;
}}

.step-row {{
  display: flex;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  justify-content: center;
}}

.step {{
  background: white;
  padding: 0.75rem 1.25rem;
  border-radius: 8px;
  font-size: 0.9rem;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
}}

.step-arrow {{
  color: var(--primary);
  font-size: 1.2rem;
}}

/* Phases bar */
.phases-bar {{
  display: flex;
  align-items: stretch;
  gap: 0.25rem;
  margin: 1.5rem 0;
  flex-wrap: wrap;
}}

.phase {{
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: white;
  padding: 1rem 0.75rem;
  border-radius: 10px;
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 80px;
}}

.phase-num {{
  font-size: 1.25rem;
  font-weight: 700;
}}

.phase-name {{
  font-size: 0.85rem;
  font-weight: 600;
}}

.phase-duration {{
  font-size: 0.75rem;
  opacity: 0.85;
}}

.phase-arrow {{
  display: flex;
  align-items: center;
  color: var(--primary);
  font-size: 1.2rem;
  padding: 0 0.25rem;
}}

/* Footer */
.doc-footer {{
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
  font-size: 0.85rem;
  border-top: 1px solid var(--border);
  margin-top: 2rem;
}}

/* Print */
@media print {{
  body {{ background: white; }}
  .cover {{ padding: 2rem; }}
  .toc {{ box-shadow: none; margin-top: 0; }}
  .section {{ box-shadow: none; break-inside: avoid; }}
  .toc ol {{ columns: 1; }}
}}

@media (max-width: 768px) {{
  .cover h1 {{ font-size: 1.75rem; }}
  .toc ol {{ columns: 1; }}
  .section {{ padding: 1.25rem; }}
  .feature-grid {{ grid-template-columns: 1fr; }}
}}
"""


def slugify(text: str) -> str:
    text = re.sub(r'[^\w\s\u0600-\u06FF-]', '', text)
    text = re.sub(r'[\s]+', '-', text.strip())
    return text[:60] or 'section'


def inline_format(text: str) -> str:
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return text


def parse_table(lines: list[str]) -> str:
    rows = [line.strip() for line in lines if line.strip().startswith('|')]
    if len(rows) < 2:
        return '\n'.join(f'<p>{inline_format(line)}</p>' for line in lines)

    html = ['<div class="table-wrap"><table>']
    header_cells = [c.strip() for c in rows[0].split('|')[1:-1]]
    html.append('<thead><tr>' + ''.join(f'<th>{inline_format(c)}</th>' for c in header_cells) + '</tr></thead>')
    html.append('<tbody>')
    for row in rows[2:]:
        cells = [c.strip() for c in row.split('|')[1:-1]]
        html.append('<tr>' + ''.join(f'<td>{inline_format(c)}</td>' for c in cells) + '</tr>')
    html.append('</tbody></table></div>')
    return '\n'.join(html)


def parse_markdown(md: str) -> tuple[str, list[dict]]:
    lines = md.split('\n')
    i = 0
    sections = []
    current = {'title': '', 'id': '', 'content': [], 'num': 0}
    section_num = 0
    toc = []

    # Skip title block until first ##
    while i < len(lines) and not lines[i].startswith('## '):
        i += 1

    while i < len(lines):
        line = lines[i]

        if line.startswith('## '):
            if current['content'] or current['title']:
                sections.append(current)
            section_num += 1
            title = line[3:].strip()
            sid = slugify(title)
            current = {'title': title, 'id': sid, 'content': [], 'num': section_num}
            toc.append({'title': title, 'id': sid, 'num': section_num})
            i += 1
            continue

        if line.startswith('### '):
            current['content'].append(f'<h3>{inline_format(line[4:].strip())}</h3>')
            i += 1
            continue

        if line.startswith('#### '):
            current['content'].append(f'<h4>{inline_format(line[5:].strip())}</h4>')
            i += 1
            continue

        if line.strip() == '---':
            i += 1
            continue

        if line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            code = '\n'.join(code_lines)
            if any(c in code for c in '┌┐└┘│├┤▼▲→'):
                current['content'].append(f'<div class="wireframe"><pre>{code}</pre></div>')
            else:
                current['content'].append(f'<pre><code>{code}</code></pre>')
            i += 1
            continue

        if line.startswith('> '):
            quote_lines = []
            while i < len(lines) and lines[i].startswith('> '):
                quote_lines.append(lines[i][2:])
                i += 1
            current['content'].append(f'<blockquote><p>{inline_format(" ".join(quote_lines))}</p></blockquote>')
            continue

        if line.startswith('|'):
            table_lines = []
            while i < len(lines) and lines[i].startswith('|'):
                table_lines.append(lines[i])
                i += 1
            current['content'].append(parse_table(table_lines))
            continue

        if line.startswith('- '):
            items = []
            while i < len(lines) and (lines[i].startswith('- ') or lines[i].startswith('  ')):
                if lines[i].startswith('- '):
                    items.append(f'<li>{inline_format(lines[i][2:].strip())}</li>')
                i += 1
            current['content'].append(f'<ul>{"".join(items)}</ul>')
            continue

        if re.match(r'^\d+\.\s', line):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s', lines[i]):
                items.append(f'<li>{inline_format(re.sub(r"^\d+\.\s*", "", lines[i]))}</li>')
                i += 1
            current['content'].append(f'<ol>{"".join(items)}</ol>')
            continue

        if line.strip():
            current['content'].append(f'<p>{inline_format(line.strip())}</p>')

        i += 1

    if current['content'] or current['title']:
        sections.append(current)

    body = []
    for sec in sections:
        body.append(f'<section class="section" id="{sec["id"]}">')
        body.append(f'<h2><span class="num">{sec["num"]}</span> {inline_format(sec["title"])}</h2>')
        body.append('\n'.join(sec['content']))
        body.append('</section>')

    return '\n'.join(body), toc


def post_process_html(html: str, doc_type: str) -> str:
    """Apply visual enhancements after markdown conversion."""
    if doc_type == 'client':
        # Feature boxes for scope section
        html = html.replace(
            '<h3>ما الذي ستحصل عليه؟</h3>\n<ul>',
            '<h3>ما الذي ستحصل عليه؟</h3><div class="feature-grid"><div class="feature-box yes"><h4>✅ ضمن نطاق المشروع</h4><ul>'
        )
        html = html.replace(
            '</ul>\n<h3>ما الذي لن يشمله المشروع؟</h3>\n<ul>',
            '</ul></div><div class="feature-box no"><h4>❌ خارج نطاق المشروع</h4><ul>'
        )
        idx = html.find('feature-box no')
        if idx > 0:
            close_idx = html.find('</ul>', idx)
            if close_idx > 0:
                close_idx += len('</ul>')
                html = html[:close_idx] + '</div></div>' + html[close_idx:]

        # Color swatches
        colors = [
            ('#2563EB', 'اللون الأساسي (أزرق)'),
            ('#10B981', 'اللون الثانوي (أخضر)'),
            ('#F59E0B', 'لون التحذير (برتقالي)'),
            ('#EF4444', 'لون الخطر (أحمر)'),
            ('#F8FAFC', 'الخلفية (رمادي فاتح)'),
            ('#1E293B', 'النص (رمادي داكن)'),
            ('#FFFFFF', 'البطاقات (أبيض)'),
        ]
        swatches = '<div class="colors">'
        for color, label in colors:
            swatches += f'<div class="color-item"><div class="swatch" style="background:{color};"></div><div><strong>{label}</strong><br><code>{color}</code></div></div>'
        swatches += '</div>'
        html = html.replace(
            '<h3>4.7 الألوان والهوية البصرية المقترحة</h3>',
            '<h3>4.7 الألوان والهوية البصرية المقترحة</h3>' + swatches
        )

        # Timeline phases bar
        phases_bar = '''
<div class="phases-bar">
  <div class="phase" style="flex:2"><span class="phase-num">1</span><span class="phase-name">التخطيط</span><span class="phase-duration">أسبوعان</span></div>
  <div class="phase-arrow">←</div>
  <div class="phase" style="flex:2"><span class="phase-num">2</span><span class="phase-name">التصميم</span><span class="phase-duration">أسبوعان</span></div>
  <div class="phase-arrow">←</div>
  <div class="phase" style="flex:8"><span class="phase-num">3</span><span class="phase-name">التطوير</span><span class="phase-duration">8 أسابيع</span></div>
  <div class="phase-arrow">←</div>
  <div class="phase" style="flex:2"><span class="phase-num">4</span><span class="phase-name">الاختبار</span><span class="phase-duration">أسبوعان</span></div>
  <div class="phase-arrow">←</div>
  <div class="phase" style="flex:1"><span class="phase-num">5</span><span class="phase-name">الإطلاق</span><span class="phase-duration">أسبوع</span></div>
</div>
<p style="text-align:center;margin:1rem 0;font-weight:600;color:var(--primary);">المدة الإجمالية: 14-15 أسبوع (3.5 شهر تقريباً)</p>
'''
        html = html.replace(
            '<h3>6.1 نظرة عامة على المراحل</h3>',
            '<h3>6.1 نظرة عامة على المراحل</h3>' + phases_bar
        )

        # Steps for next steps
        steps_html = '''
<div class="steps">
  <div class="step-row">
    <div class="step">① مراجعة العرض</div>
    <span class="step-arrow">↓</span>
    <div class="step">② اعتماد النطاق والجدول</div>
    <span class="step-arrow">↓</span>
    <div class="step">③ توقيع العقد</div>
    <span class="step-arrow">↓</span>
    <div class="step">④ تسليم المتطلبات</div>
    <span class="step-arrow">↓</span>
    <div class="step">⑤ انطلاقة المشروع 🚀</div>
  </div>
</div>
'''
        html = re.sub(
            r'<h2><span class="num">\d+</span> 14\. الخطوات التالية</h2>',
            lambda m: m.group(0) + steps_html,
            html,
            count=1
        )
        html = re.sub(
            r'(<div class="steps">.*?</div>\n)\s*<pre><code>①.*?</code></pre>',
            r'\1',
            html,
            flags=re.DOTALL
        )

    if doc_type == 'developer':
        # Tech stack cards
        stack = '''
<div class="cards">
  <div class="card"><h4>🖥️ Frontend</h4><p>Vue.js 3 + Pinia + Vue Router + TailwindCSS</p></div>
  <div class="card"><h4>⚙️ Backend</h4><p>Laravel 11 + Sanctum + Horizon + MySQL</p></div>
  <div class="card"><h4>⛓️ Blockchain</h4><p>TRC20 + TronGrid API + iexbase/tron-api</p></div>
  <div class="card"><h4>🔐 Security</h4><p>AES-256 + 2FA + KMS + Cold Wallet</p></div>
</div>
'''
        html = html.replace(
            '<h3>2.2 تقسيم المسؤوليات</h3>',
            '<h3>2.2 تقسيم المسؤوليات</h3>' + stack
        )

    return html


def build_html(md_path: Path, config: dict) -> str:
    md = md_path.read_text(encoding='utf-8')

    # Extract cover info
    lines = md.split('\n')
    title = lines[0].lstrip('# ').strip()
    subtitle = ''
    for line in lines[1:6]:
        if line.startswith('## '):
            subtitle = line[3:].strip()
            break

    meta = {}
    for line in lines:
        if '**الإصدار:**' in line:
            meta['version'] = re.search(r'\*\*الإصدار:\*\*\s*(.+)', line).group(1).strip()
        if '**التاريخ:**' in line:
            meta['date'] = re.search(r'\*\*التاريخ:\*\*\s*(.+)', line).group(1).strip()
        if '**الغرض:**' in line:
            meta['purpose'] = re.search(r'\*\*الغرض:\*\*\s*(.+)', line).group(1).strip()
        if '**الحالة:**' in line:
            meta['status'] = re.search(r'\*\*الحالة:\*\*\s*(.+)', line).group(1).strip()

    body, toc = parse_markdown(md)
    doc_type = config.get('type', 'developer')
    body = post_process_html(body, doc_type)
    css = BASE_CSS.replace('{{', '{').replace('}}', '}')
    for key, value in config['colors'].items():
        css = css.replace('{' + key + '}', value)

    toc_html = '<nav class="toc"><h2>فهرس المحتويات</h2><ol>'
    for item in toc:
        toc_html += f'<li><a href="#{item["id"]}">{item["num"]}. {item["title"]}</a></li>'
    toc_html += '</ol></nav>'

    meta_items = []
    if meta.get('version'):
        meta_items.append(f'<span>الإصدار: {meta["version"]}</span>')
    if meta.get('date'):
        meta_items.append(f'<span>التاريخ: {meta["date"]}</span>')
    if meta.get('status'):
        meta_items.append(f'<span>الحالة: {meta["status"]}</span>')

    purpose = meta.get('purpose', config.get('purpose', ''))

    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>{css}</style>
</head>
<body>
  <header class="cover">
    <div class="cover-content">
      <div class="badge">{config["badge"]}</div>
      <h1>{title}</h1>
      <p class="subtitle">{subtitle}</p>
      {f'<p style="opacity:0.85;max-width:600px;margin:0 auto 1.5rem;font-size:0.95rem;">{purpose}</p>' if purpose else ''}
      <div class="meta">{"".join(meta_items)}</div>
    </div>
  </header>

  {toc_html}

  <main class="container">
    {body}
    <footer class="doc-footer">
      <p>{config["footer"]}</p>
      <p style="margin-top:0.5rem;">يوليو 2026 — جميع الحقوق محفوظة</p>
    </footer>
  </main>
</body>
</html>'''


def main():
    base = Path(__file__).parent.parent
    out = Path(__file__).parent

    configs = [
        {
            'md': base / '01-دليل-المطورين-USDT-Wallet.md',
            'out': out / '01-دليل-المطورين.html',
            'colors': {
                'primary': '#2563eb',
                'primary_dark': '#1d4ed8',
                'primary_light': '#dbeafe',
                'accent': '#7c3aed',
            },
            'badge': 'وثيقة تقنية — فريق التطوير',
            'type': 'developer',
            'purpose': '',
            'footer': 'هذه الوثيقة مرجع تقني لفريق التطوير. أي تعديل على النطاق أو القرارات المعمارية يجب توثيقه واعتماده من أصحاب المصلحة.',
        },
        {
            'md': base / '02-عرض-العميل-USDT-Wallet.md',
            'out': out / '02-عرض-العميل.html',
            'colors': {
                'primary': '#059669',
                'primary_dark': '#047857',
                'primary_light': '#d1fae5',
                'accent': '#0891b2',
            },
            'badge': 'عرض مشروع — موجه للعميل',
            'type': 'client',
            'purpose': '',
            'footer': 'هذا العرض أولي وقابل للتعديل بناءً على متطلبات العميل المحددة وميزانيته.',
        },
    ]

    for cfg in configs:
        html = build_html(cfg['md'], cfg)
        cfg['out'].write_text(html, encoding='utf-8')
        print(f'Generated: {cfg["out"]}')


if __name__ == '__main__':
    main()

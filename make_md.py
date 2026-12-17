"""Turns the four legal HTML pages into GitHub-readable markdown. Needs SUPPORT_EMAIL in the environment."""
import html
import os
import re

EMAIL = os.environ["SUPPORT_EMAIL"]


def tbl(t):
    rows = re.findall(r"<tr>(.*?)</tr>", t, flags=re.S)
    out = []
    for i, r in enumerate(rows):
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd]>(.*?)</t[hd]>", r, flags=re.S)]
        out.append("| " + " | ".join(cells) + " |")
        if i == 0:
            out.append("|" + "---|" * len(cells))
    return "\n" + "\n".join(out) + "\n"


def conv(fn):
    s = open(fn).read()
    title = re.search(r"<h1>(.*?)</h1>", s).group(1)
    meta = re.search(r'<div class="meta">(.*?)</div>', s).group(1)
    body = s[s.index("</div>", s.index('class="meta"')) + 6 : s.index("<footer>")]
    body = re.sub(r"<table>(.*?)</table>", lambda m: tbl(m.group(1)), body, flags=re.S)
    body = re.sub(r"<h2>(.*?)</h2>", r"\n## \1\n", body)
    body = re.sub(r"<li>(.*?)</li>", r"- \1", body, flags=re.S)
    body = re.sub(r"<ol>|</ol>|<ul>|</ul>", "\n", body)
    body = re.sub(r"<strong>(.*?)</strong>", r"**\1**", body)
    body = re.sub(
        r'<a href="([^"]+)">(.*?)</a>',
        lambda m: "[%s](%s)" % (m.group(2), m.group(1).replace("index.html", "README.md").replace(".html", ".md")),
        body,
    )
    body = re.sub(r"<p>(.*?)</p>", r"\n\1\n", body, flags=re.S)
    body = html.unescape(re.sub(r"<[^>]+>", "", body))
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    meta = html.unescape(re.sub(r"<[^>]+>", "", meta))
    return f"# {title}\n\n{meta}\n\n{body}\n\nQuestions? Email {EMAIL}.\n"


for src, dst in [
    ("index.html", "README.md"),
    ("privacy.html", "privacy.md"),
    ("terms.html", "terms.md"),
    ("delete-account.html", "delete-account.md"),
]:
    open(dst, "w").write(conv(src))
print("ok")

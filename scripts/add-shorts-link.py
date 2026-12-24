"""Add one 'Shorts' link to the live home page (nav + footer). Idempotent; changes nothing else."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
if 'href="/shorts/"' not in s:
    for old in ('<a href="/blog/">Insights</a>', '<a href="/blog/">Blog</a>'):
        s = s.replace(old, old + '<a href="/shorts/">Shorts</a>', 1)
    p.write_text(s, encoding="utf-8")

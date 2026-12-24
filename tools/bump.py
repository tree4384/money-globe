"""版の番号を1つ上げる: sw.js の CACHE と index.html の MG_V を同じ番号にする。アプリの中身を直したら、コミットの前に
  python3 -I tools/bump.py
"""
import os, re
D = os.path.dirname(os.path.abspath(__file__)) + "/../"
sw = open(D + "sw.js", encoding="utf-8").read()
ix = open(D + "index.html", encoding="utf-8").read()
n = int(re.search(r'const CACHE = "money-globe-(\d+)"', sw).group(1)) + 1
sw = re.sub(r'(const CACHE = "money-globe-)\d+"', lambda m: m.group(1) + str(n) + '"', sw, count=1)
ix, k = re.subn(r"window\.MG_V=\d+", "window.MG_V=" + str(n), ix, count=1)
assert k == 1, "index.html に MG_V が無い"
open(D + "sw.js", "w", encoding="utf-8").write(sw)
open(D + "index.html", "w", encoding="utf-8").write(ix)
print("money-globe-" + str(n))

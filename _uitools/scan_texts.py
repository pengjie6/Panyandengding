import re, glob, os

files = []
for pat in ['Assets/_Content/Prefab/UI/**/*.prefab', 'Assets/_Content/Scene/*.unity',
            'Assets/_Content/Scenes/*.unity', 'Assets/Resources/**/*.prefab']:
    files += glob.glob(pat, recursive=True)

seen = set()
for f in files:
    try:
        s = open(f, encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    for m in re.finditer(r'm_text:\s*("[^"]*"|[^\n]*)', s):
        t = m.group(1).strip().strip('"')
        if not t or t in seen:
            continue
        try:
            dec = t.encode('utf-8').decode('unicode_escape')
        except Exception:
            dec = t
        if re.search(r'[\u4e00-\u9fff]', dec):
            seen.add(t)
            print(os.path.basename(f), '|', repr(dec))

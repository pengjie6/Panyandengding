import os, re, json, sys

ASSETS = r"D:/unitystudy/project/55/Assets"

def load_guid_map():
    m = {}
    for dp, dn, fn in os.walk(ASSETS):
        for f in fn:
            if f.endswith('.meta'):
                p = os.path.join(dp, f)
                try:
                    t = open(p, encoding='utf-8', errors='ignore').read(300)
                except Exception:
                    continue
                g = re.search(r'guid: ([0-9a-f]{32})', t)
                if g:
                    m[g.group(1)] = p[:-5]
    return m

GUIDS = load_guid_map()

def parse(path):
    t = open(path, encoding='utf-8', errors='ignore').read()
    docs = re.split(r'\n--- !u!', t)
    objects = {}
    for d in docs[1:]:
        head, body = d.split('\n', 1)
        cls, fid = head.split(' &')
        objects[fid] = (cls, body)
    names = {}
    for fid, (cls, body) in objects.items():
        if cls == '1':
            m = re.search(r'\n  m_Name: (.*)', body)
            if m:
                names[fid] = m.group(1).strip()
    out = []
    for fid, (cls, body) in objects.items():
        if cls not in ('114', '222', '223'):
            continue
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        go = g.group(1) if g else None
        nm = names.get(go, '?')
        sp = re.search(r'm_Sprite: \{fileID: \d+, guid: ([0-9a-f]{32})', body)
        col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+), a: ([-\d.e]+)\}', body)
        act = re.search(r'm_Enabled: (\d)', body)
        item = {'file': os.path.basename(path), 'obj': nm, 'cls': cls,
                'sprite': GUIDS.get(sp.group(1), sp.group(1)) if sp else None,
                'color': [round(float(x), 2) for x in col.groups()] if col else None}
        txt = re.search(r'\n  m_text: (.*)', body)
        if txt:
            s = txt.group(1).strip()
            if s.startswith('"'):
                try:
                    s = json.loads(s)
                except Exception:
                    pass
            item['text'] = s
        fs = re.search(r'm_fontSize: ([-\d.]+)', body)
        if fs:
            item['fontSize'] = fs.group(1)
        out.append(item)
    return out

def main():
    files = []
    for base in ['_Content/Prefab/UI', 'AdSDK/Resources', '_Content/Scenes']:
        for dp, dn, fn in os.walk(os.path.join(ASSETS, base)):
            for f in fn:
                if f.endswith(('.prefab', '.unity')):
                    files.append(os.path.join(dp, f))
    res = {}
    for f in files:
        try:
            res[os.path.relpath(f, ASSETS).replace('\\', '/')] = parse(f)
        except Exception as e:
            res[os.path.relpath(f, ASSETS)] = ['ERR ' + str(e)]
    json.dump(res, open(r"D:/unitystudy/project/55/_uitools/ui_objects.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for f, items in res.items():
        print('==', f)
        for it in items:
            if not isinstance(it, dict):
                print('  ', it); continue
            print('   [%s] %s color=%s sprite=%s text=%r fs=%s' % (
                it['cls'], it['obj'], it['color'],
                (it['sprite'] or '').replace(ASSETS + '\\', '').replace('\\', '/')[-55:],
                it.get('text'), it.get('fontSize')))

main()

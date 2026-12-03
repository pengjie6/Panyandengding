import os, re, json, collections

ASSETS = r"D:/unitystudy/project/55/Assets"

def collect_images():
    imgs = {}
    for dp, dn, fn in os.walk(ASSETS):
        for f in fn:
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.psd', '.tga')):
                p = os.path.join(dp, f)
                m = p + '.meta'
                if os.path.exists(m):
                    t = open(m, encoding='utf-8', errors='ignore').read()
                    mm = re.search(r'guid:\s*([0-9a-f]{32})', t)
                    if mm:
                        imgs[mm.group(1)] = p.replace('\\', '/')
    return imgs

def main():
    imgs = collect_images()
    print('total images:', len(imgs))
    targets = []
    for base in ['_Content', 'AdSDK']:
        for dp, dn, fn in os.walk(os.path.join(ASSETS, base)):
            for f in fn:
                if f.endswith(('.unity', '.prefab', '.mat', '.asset')):
                    targets.append(os.path.join(dp, f))
    usage = collections.defaultdict(set)
    for p in targets:
        t = open(p, encoding='utf-8', errors='ignore').read()
        for g in set(re.findall(r'guid: ([0-9a-f]{32})', t)):
            if g in imgs:
                usage[g].add(p.replace('\\', '/').replace(ASSETS + '/', ''))
    rows = []
    for g, v in usage.items():
        p = imgs[g]
        rows.append({'path': p.replace(ASSETS + '/', ''), 'guid': g, 'files': sorted(v)})
    rows.sort(key=lambda x: x['path'])
    print('used images:', len(rows))
    for r in rows:
        print(r['path'], '|', len(r['files']), '|', ';'.join(x for x in r['files'] if x.endswith('.prefab'))[:120])
    json.dump(rows, open(r"D:/unitystudy/project/55/_uitools/used_images.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

main()

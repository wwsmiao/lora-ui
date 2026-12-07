# -*- coding: utf-8 -*-
"""Generate data + optimized thumbnails for the LoraUI showcase site.
Usage: <ComfyUI venv python> tools/build.py
"""
import os, re, json
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r'G:\ComfyUI\models\loras\店铺售卖lora\最终结果'
OUT_DATA = os.path.join(ROOT, 'data', 'models.json')
OUT_IMG = os.path.join(ROOT, 'assets', 'thumbs')

# ---- Category design -------------------------------------------------------
# Krea2 models are grouped by base-model family; Z-Image models keep role groups.
CATEGORY_KREA2 = 'Krea2 明星'
CATEGORY_Z_GUFENG = 'Z-Image 国风'
CATEGORY_Z_MINGXING = 'Z-Image 明星'
CATEGORY_Z_ORIGINAL = 'Z-Image 原创'
CATEGORY_Z_OTHER = 'Z-Image 其他'

Z_CATEGORY_MAP = {
    CATEGORY_Z_GUFENG: [
        '元瑶','叶荷','赵莹莹','涵芸芝','燕如嫣','玄骨','紫灵','紫琼',
        '伊轻舞','绿莺','李慕婉','阿朱','徐莉芝','碧瑶','陆雪琪','苏婉晴',
        '陆念','公孙杏','程灵','魅姬','银月','韩立','黑衣元瑶','凌玉灵',
        '南宫婉','宋玉','子曦','慕沛灵','文思月','晚晴','柳玉','梅凝',
    ],
    CATEGORY_Z_MINGXING: [
        '杨雪','裴秀智','qiyazia','杨颖','白鹿','韩孝周','李莉','胡小白',
        '姜仁卿','刘诗诗','藤水小樱','唐嫣','张元英','徐睿知','小玲',
        '韩素希','金泰希','宋慧慧','李小冉','石川玲','yien',
    ],
    CATEGORY_Z_ORIGINAL: ['小恩雅','兔小然','hongdie'],
}

def category_of(name, family):
    if family == 'krea2':
        return CATEGORY_KREA2
    for cat, names in Z_CATEGORY_MAP.items():
        if name in names:
            return cat
    return CATEGORY_Z_OTHER

# ---- Parsers ---------------------------------------------------------------
def parse_kv(lines):
    kv = {}
    for ln in lines:
        m = re.match(r'^(.+?)[：:]\s*(.+)$', ln.strip())
        if m:
            kv[m.group(1).strip()] = m.group(2).strip()
    return kv

def parse_prompts_z(text):
    parts = re.split(r'\[\d{2}\]', text)
    return [p.strip() for p in parts[1:] if p.strip()]

def parse_field(text, pattern, default=''):
    m = re.search(pattern, text, re.M)
    return m.group(1).strip() if m else default

def parse_meta_krea2(text):
    trigger = parse_field(text, r'【触发词】\s*\n\s*(\S+)')
    model_file = parse_field(text, r'LoRA 文件\s*:\s*(\S+)')
    train_base = parse_field(text, r'基础模型\s*:\s*(.+)')
    text_enc = parse_field(text, r'文本编码\s*:\s*(.+)')
    vae = parse_field(text, r'VAE\s*:\s*(.+)')
    weight = parse_field(text, r'LoRA 权重\s*:\s*(.+)')
    sampler = parse_field(text, r'采样器\s*:\s*(.+)')
    steps = parse_field(text, r'步数\s*:\s*(.+)')
    cfg = parse_field(text, r'CFG\s*:\s*(.+)')
    size = parse_field(text, r'分辨率\s*:\s*(.+)')
    sampler_full = ' / '.join(x for x in [sampler, f'{steps} 步' if steps else '', f'cfg {cfg}' if cfg else ''] if x)

    sections = re.split(r'^---\s*\d+.*?---\s*$', text, flags=re.M)
    prompts = []
    for sec in sections[1:]:
        lines = [ln.strip() for ln in sec.splitlines() if ln.strip()]
        if lines:
            prompts.append('\n'.join(lines))

    return {
        'trigger': trigger,
        'weight': weight,
        'outWeight': '',
        'trainBase': train_base,
        'inferBase': train_base,
        'textEncoder': text_enc,
        'vae': vae,
        'sampler': sampler_full,
        'size': size,
        'structure': '触发词 + 场景描述',
        'suffix': '',
        'modelFile': model_file,
        'prompts': prompts,
    }

def make_thumb(src, dst, width=480, quality=80):
    with Image.open(src) as im:
        im = im.convert('RGB')
        if im.width > width:
            h = round(im.height * width / im.width)
            im = im.resize((width, h), Image.LANCZOS)
        im.save(dst, 'JPEG', quality=quality, optimize=True, progressive=True)

def process_model(folder, rel_name, family, models):
    desc_path = os.path.join(folder, '说明.txt')
    if not os.path.exists(desc_path):
        print('SKIP no 说明.txt:', rel_name)
        return
    text = open(desc_path, encoding='utf-8-sig', errors='replace').read()

    if family == 'krea2':
        meta = parse_meta_krea2(text)
        name = rel_name.split('_')[0]
        slug = 'krea2_' + re.sub(r'[\\/:*?"<>|]', '_', rel_name)
    else:
        head = text.split('=====')[0]
        kv = parse_kv(head.splitlines())
        name = re.sub(r'^\d+\.', '', rel_name).strip()
        slug = re.sub(r'[\\/:*?"<>|]', '_', rel_name)
        weight_raw = kv.get('推荐权重', '')
        weight_parts = re.split(r'\s+出图权重[：:]\s*', weight_raw)
        meta = {
            'trigger': kv.get('触发词', ''),
            'weight': weight_parts[0].strip(),
            'outWeight': weight_parts[1].strip() if len(weight_parts) > 1 else kv.get('出图权重', ''),
            'trainBase': kv.get('训练底模', ''),
            'inferBase': kv.get('推理底模', ''),
            'textEncoder': kv.get('文本编码器', ''),
            'vae': kv.get('VAE', ''),
            'sampler': kv.get('采样参数', ''),
            'size': kv.get('画面尺寸', ''),
            'structure': kv.get('提示词结构', ''),
            'suffix': kv.get('写实后缀', ''),
            'modelFile': kv.get('模型', '').replace('模型\\', ''),
            'prompts': parse_prompts_z(text),
        }

    sts = [f for f in os.listdir(folder) if f.lower().endswith('.safetensors')]
    if sts and not meta['modelFile']:
        meta['modelFile'] = sts[0]

    pngs = sorted(f for f in os.listdir(folder) if f.lower().endswith('.png'))
    out_dir = os.path.join(OUT_IMG, slug)
    os.makedirs(out_dir, exist_ok=True)
    thumbs = []
    for i, png in enumerate(pngs):
        dst = os.path.join(out_dir, f'{i+1:02d}.jpg')
        if not os.path.exists(dst):
            make_thumb(os.path.join(folder, png), dst)
        thumbs.append(f'assets/thumbs/{slug}/{i+1:02d}.jpg')

    models.append({
        'id': slug,
        'name': name,
        'folder': rel_name,
        'family': family,
        'category': category_of(name, family),
        'trigger': meta['trigger'],
        'weight': meta['weight'],
        'outWeight': meta['outWeight'],
        'trainBase': meta['trainBase'],
        'inferBase': meta['inferBase'],
        'textEncoder': meta['textEncoder'],
        'vae': meta['vae'],
        'sampler': meta['sampler'],
        'size': meta['size'],
        'structure': meta['structure'],
        'suffix': meta['suffix'],
        'modelFile': meta['modelFile'],
        'modelSize': os.path.getsize(os.path.join(folder, sts[0])) if sts else 0,
        'images': thumbs,
        'prompts': meta['prompts'],
    })
    print(f'{rel_name:28s} cat={models[-1]["category"]:16s} imgs={len(thumbs)} prompts={len(meta["prompts"])}')

def main():
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    os.makedirs(OUT_IMG, exist_ok=True)

    models = []

    # Source is organized into family folders: z_image_turbo/ and krea2/.
    # Also tolerate a flat layout for older sources.
    source_roots = [
        ('zimage', os.path.join(SRC, 'z_image_turbo')),
        ('krea2', os.path.join(SRC, 'krea2')),
    ]
    found_family = False
    for family, root in source_roots:
        if os.path.isdir(root):
            found_family = True
            for d in sorted(os.listdir(root)):
                p = os.path.join(root, d)
                if os.path.isdir(p):
                    process_model(p, d, family, models)

    if not found_family:
        for d in sorted(os.listdir(SRC)):
            p = os.path.join(SRC, d)
            if os.path.isdir(p):
                process_model(p, d, 'zimage', models)

    with open(OUT_DATA, 'w', encoding='utf-8') as f:
        json.dump(models, f, ensure_ascii=False, indent=2)

    counts = {}
    for m in models:
        counts[m['category']] = counts.get(m['category'], 0) + 1
    print('\nTOTAL', len(models), 'models ->', OUT_DATA)
    for k, v in counts.items():
        print(f'  {k}: {v}')

if __name__ == '__main__':
    main()

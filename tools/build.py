# -*- coding: utf-8 -*-
"""Generate data + optimized thumbnails for the LoRA showcase site.
Usage: <ComfyUI venv python> tools/build.py
"""
import os, re, json, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r'G:\ComfyUI\models\loras\店铺售卖lora\最终结果'
OUT_DATA = os.path.join(ROOT, 'data', 'models.json')
OUT_IMG = os.path.join(ROOT, 'assets', 'thumbs')

# ---- Category mapping (edit here to regroup models) ----
CATEGORY_MAP = {
    '国风仙侠': [
        '元瑶','叶荷','赵莹莹','涵芸芝','燕如嫣','玄骨','紫灵','紫琼',
        '伊轻舞','绿莺','李慕婉','阿朱','徐莉芝','碧瑶','陆雪琪','苏婉晴',
        '陆念','公孙杏','程灵','魅姬','银月','韩立','黑衣元瑶','凌玉灵',
        '南宫婉','宋玉','子曦','慕沛灵','文思月','晚晴','柳玉','梅凝',
    ],
    '明星真人': [
        '杨雪','裴秀智','qiyazia','杨颖','白鹿','韩孝周','李莉','胡小白',
        '姜仁卿','刘诗诗','藤水小樱','唐嫣','张元英','徐睿知','小玲',
        '韩素希','金泰希','宋慧慧','李小冉','石川玲','yien',
    ],
    '原创角色': ['小恩雅','兔小然','hongdie'],
}

def category_of(name):
    for cat, names in CATEGORY_MAP.items():
        if name in names:
            return cat
    return '其他'

def parse_kv(lines):
    kv = {}
    for ln in lines:
        m = re.match(r'^(.+?)[：:]\s*(.+)$', ln.strip())
        if m:
            kv[m.group(1).strip()] = m.group(2).strip()
    return kv

def parse_prompts(text):
    # prompts are numbered [01] ... [10]
    parts = re.split(r'\[\d{2}\]', text)
    return [p.strip() for p in parts[1:] if p.strip()]

def make_thumb(src, dst, width=480, quality=80):
    with Image.open(src) as im:
        im = im.convert('RGB')
        if im.width > width:
            h = round(im.height * width / im.width)
            im = im.resize((width, h), Image.LANCZOS)
        im.save(dst, 'JPEG', quality=quality, optimize=True, progressive=True)
        return im.size

def main():
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    os.makedirs(OUT_IMG, exist_ok=True)

    dirs = sorted(d for d in os.listdir(SRC) if os.path.isdir(os.path.join(SRC, d)))
    models = []
    for d in dirs:
        folder = os.path.join(SRC, d)
        desc_path = os.path.join(folder, '说明.txt')
        if not os.path.exists(desc_path):
            print('SKIP no 说明.txt:', d)
            continue
        text = open(desc_path, encoding='utf-8-sig', errors='replace').read()
        head = text.split('=====')[0]
        kv = parse_kv(head.splitlines())
        name = re.sub(r'^\d+\.', '', d).strip()
        slug = re.sub(r'[\\/:*?"<>|]', '_', d)

        # safetensors
        sts = [f for f in os.listdir(folder) if f.lower().endswith('.safetensors')]
        model_file = sts[0] if sts else kv.get('模型', '').replace('模型\\', '')

        # images
        pngs = sorted(f for f in os.listdir(folder) if f.lower().endswith('.png'))
        out_dir = os.path.join(OUT_IMG, slug)
        os.makedirs(out_dir, exist_ok=True)
        thumbs = []
        for i, png in enumerate(pngs):
            dst = os.path.join(out_dir, f'{i+1:02d}.jpg')
            if not os.path.exists(dst):
                make_thumb(os.path.join(folder, png), dst)
            thumbs.append(f'assets/thumbs/{slug}/{i+1:02d}.jpg')

        prompts = parse_prompts(text)

        models.append({
            'id': slug,
            'name': name,
            'folder': d,
            'category': category_of(name),
            'trigger': kv.get('触发词', ''),
            'weight': kv.get('推荐权重', ''),
            'outWeight': kv.get('出图权重', ''),
            'trainBase': kv.get('训练底模', ''),
            'inferBase': kv.get('推理底模', ''),
            'textEncoder': kv.get('文本编码器', ''),
            'vae': kv.get('VAE', ''),
            'sampler': kv.get('采样参数', ''),
            'size': kv.get('画面尺寸', ''),
            'structure': kv.get('提示词结构', ''),
            'suffix': kv.get('写实后缀', ''),
            'modelFile': model_file,
            'modelSize': os.path.getsize(os.path.join(folder, sts[0])) if sts else 0,
            'images': thumbs,
            'prompts': prompts,
        })
        print(f'{d:20s} cat={models[-1]["category"]:6s} imgs={len(thumbs)} prompts={len(prompts)}')

    with open(OUT_DATA, 'w', encoding='utf-8') as f:
        json.dump(models, f, ensure_ascii=False, indent=2)
    print('\nTOTAL', len(models), 'models ->', OUT_DATA)

if __name__ == '__main__':
    main()

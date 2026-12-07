# LoraUI · 私密lora聚合站

静态展示站，固定列网格卡片布局（每行固定数量），展示 `G:\ComfyUI\models\loras\店铺售卖lora\最终结果` 下全部 LoRA 模型。站点图标见 `favicon.svg` / `favicon.png` / `apple-touch-icon.png`。

## 功能

- 103 款模型，10 张预览图 / 10 条生图提示词 / 完整参数
- 分类筛选（Krea2 明星 / Z-Image 国风 / Z-Image 明星 / Z-Image 原创）+ 关键词搜索
- 点击卡片弹出详情：参数、预览画廊、一键复制提示词、大图查看
- 响应式固定列网格：桌面 5 列 / 小桌面 4 列 / 平板 3 列 / 手机 2 列，每行数量固定
- 前端密码验证：未登录跳转 `login.html`，验证后按后台设置的有效期保留
- 后台管理：隐藏入口 `vvm-console-9k7p.html` 可设置/更改访问密码、后台密码、浏览器有效期（不要公开该地址）

## 密码与后台

默认密码（请尽快修改）：

| 项目 | 默认值 |
|---|---|
| 访问密码 | `vvmao2026` |
| 后台密码 | `admin2026` |
| 浏览器有效期 | 24 小时 |

后台入口（仅自己保存）：`http://localhost:8765/vvm-console-9k7p.html` 或 `https://wwsmiao.github.io/lora-ui/vvm-console-9k7p.html`

- 后台保存设置：立即在当前浏览器生效。
- 全站生效：下载 `config.js`，替换仓库根目录同名文件并推送。
- 密码以加盐 SHA-256 存储，配置文件不含明文。静态站点仅适合做基础访问控制，不适合承载高安全等级的秘密。

## 本地预览

```bash
cd C:\project\lora_ui
python -m http.server 8765
# 浏览器打开 http://localhost:8765
```

## 数据更新

源模型文件夹内容变更后，重新生成数据 + 缩略图：

```bash
"G:/ComfyUI/venv/Scripts/python.exe" C:\project\lora_ui\tools\build.py
```

分类映射在 `tools/build.py` 顶部的 `CATEGORY_KREA2` / `Z_CATEGORY_MAP` 中修改。源目录按底模分组：`z_image_turbo/`、`krea2/`。

## 目录

```
index.html          模型库页面（含登录守卫）
login.html          前端登录页
vvm-console-9k7p.html  隐藏后台管理页
config.js           全站密码与有效期配置
auth.js             密码哈希 / 登录状态 / 配置读写
auth.css            登录与后台样式
styles.css          设计系统（参考 design.md 瀑布流风格）
app.js              筛选 / 搜索 / 详情弹窗 / 复制
data/models.json    模型元数据（由 build.py 生成）
assets/thumbs/      预览缩略图（480px JPEG，由 build.py 生成）
tools/build.py      数据生成脚本
```

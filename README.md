# 薇薇的猫 · LoRA 模型库

静态展示站，瀑布流卡片风格，展示 `G:\ComfyUI\models\loras\店铺售卖lora\最终结果` 下全部 LoRA 模型。

## 功能

- 56 款模型，10 张预览图 / 10 条生图提示词 / 完整参数
- 分类筛选（国风仙侠 / 明星真人 / 原创角色）+ 关键词搜索
- 点击卡片弹出详情：参数、预览画廊、一键复制提示词、大图查看
- 响应式瀑布流：桌面 5 列 / 平板 3 列 / 手机 2 列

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

分类映射在 `tools/build.py` 顶部的 `CATEGORY_MAP` 中修改。

## 目录

```
index.html          页面结构
styles.css          设计系统（参考 design.md 瀑布流风格）
app.js              筛选 / 搜索 / 详情弹窗 / 复制
data/models.json    模型元数据（由 build.py 生成）
assets/thumbs/      预览缩略图（480px JPEG，由 build.py 生成）
tools/build.py      数据生成脚本
```

# ComfyUI-Mobile-Studio

独立的 ComfyUI 移动端控制与桌面效率工具箱插件，零节点侵入，可单独安装使用，也可与 [`ComfyUI-NovelAI-Pro`](https://github.com/zabei72/ComfyUI-NovelAI-Pro) 无缝联动。

## 核心功能

1. **手机端 PWA 控制面板（`/mobile/`）**
   - 暗夜磨砂玻璃界面，支持添加到手机桌面全屏运行。
   - **兼容旧路径**：访问 `/novelai_mobile/` 或 `/novelai_mobile` 会自动 `302` 跳转到 `/mobile/`，已缓存的旧静态资源请求也可正常响应。
   - 支持直接加载并编译任意 ComfyUI 工作流 JSON（在独立草稿目录 `user/default/novelai_mobile_drafts/` 中修改运行，绝不覆盖原版工作流文件）。
   - 覆盖全节点三态（启用 / 旁路 / 静音）参数编辑、正负面甲/乙/甲+乙分栏、角色分区触摸拖动与 X/Y 手动数值微调、浪白带图画风网格选择器、相册传图 + 手指涂抹局部重绘蒙版、无数据图库分页浏览与可选 PIN 码锁。

2. **全通道图片元数据与隐写检测**
   - 扫描 PNG `tEXt/iTXt/zTXt/eXIf`、JPEG APP1 EXIF/COM/XMP、WebP/AVIF/GIF 以及 NovelAI Alpha (`stealth_png*`) / RGB (`stealth_rgb*`) 像素级隐写。
   - 在手机端支持相册传图检测、图库与实时出图全屏看图内一键检测，并结构化提取参数。

3. **反重力配方桥（Recipe Bridge）**
   - 桌面端顶部栏「加载配方」按钮、`Alt+L` 快捷键、拖拽 `.naicard.json` 自动拦截。
   - 主配方文件默认位于 `ComfyUI/user/default/nai_recipe_latest.naicard.json`（同级 `nai_recipe_history/` 自动保留最近 20 条快照）。
   - 逐项勾选记忆、正/负面甲乙目标记忆、替换/追加/插入模式记忆，只填入画布不自动生图。

4. **预览默认无数据 + 一键直发 Photoshop**
   - 自动清洗 `PreviewImage` 预览图中的 PNG 元数据与 NovelAI 隐写（可在 ComfyUI 设置中切换开关）。
   - 支持在图片节点工具条一键以「新建文档」或「置入图层」方式无数据直发本机 Photoshop。

## 安装方式

将本仓库克隆到 ComfyUI 的 `custom_nodes` 目录并重启 ComfyUI：

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/zabei72/ComfyUI-Mobile-Studio.git
```

安装依赖（通常 ComfyUI 已自带）：

- `Pillow >= 9.5.0`
- `numpy >= 1.23.0`

## 可选联动说明

- **搭配 `ComfyUI-NovelAI-Pro`**：在手机端「更多 → 账号与第三方中转站」自动启用多账号与中转站一键切换及实时额度查询；未安装时该卡片会安静提示，不影响其他任何功能。
- **搭配浪白 NovelAI Studio**：自动只读同步 `%APPDATA%\novelai-image-desktop` 里的风格预设、分组顺序（`stylePromptPresetGroups`）与排序规则（`sortOrder` 等），通过独立路由 `/mobile_studio/style_file` 安全输出缩略图；未安装浪白软件时静默返回空列表。

## 配置与数据兼容性

为无缝继承从 `ComfyUI-NovelAI-Pro` 拆分前的使用记录，本插件默认继续读写以下用户目录文件：

- `ComfyUI/user/default/novelai_genytools_prefs.json`（偏好设置，可通过 `COMFYUI_MOBILE_STUDIO_PREFS_PATH` 覆盖）
- `ComfyUI/user/default/nai_recipe_latest.naicard.json`（配方主文件）
- `ComfyUI/user/default/novelai_mobile_config.json`（PIN 锁、图库路径与激活工作流）
- `ComfyUI/user/default/novelai_mobile_drafts/`（独立草稿目录）

## 开源协议

MIT License

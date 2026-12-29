# Moonix Wrapped 安装与开发指南

## 手动安装

将仓库内完整的 [moonix-wrapped](../) 目录复制到支持 Agent Skills 的客户端。以 Codex 项目为例，安装后文件应位于 `.agents/skills/moonix-wrapped/SKILL.md`。保留同级的 `agents`、`assets`、`examples`、`references` 和 `scripts` 目录。更新旧安装时请检查客户端是否仍启用了旧副本，以免出现两个入口。

安装后新开对话，试着说「用 Moonix Wrapped 的虚构示例给我看看效果」。安装 Skill 本身不会连接账号。生成个人报告前，先[选择记录来源](../SKILL.md#选择记录来源)。可以使用 Moonix 或其他录音产品的已授权连接，也可直接提供导出。仅有会议摘要时通常无法判断哪些话属于本人。

## 构建报告

以下命令在包含 [SKILL.md](../SKILL.md) 的目录中执行。使用 Python 3.9 或更高版本。若本机的解释器名为 `python3`，下文命令也相应替换。

**先检查输入。** 只需 Python 标准库，无需联网、安装浏览器或写出报告。

```bash
python scripts/verify_delivery.py examples/demo.json --check-only
```

**再生成与验收。** 建议使用独立 Python 环境。已装好的依赖无需重复安装。

```bash
python -m pip install fonttools playwright
python -m playwright install chromium
python scripts/build_report.py examples/demo.json /tmp/moonix-demo.html
python scripts/verify_delivery.py examples/demo.json /tmp/moonix-demo.html
```

- 体验互动时将两处输入都换为 [interactive.json](../examples/interactive.json)。示例及[手机](../examples/reference-mobile.png)、[桌面](../examples/reference-desktop.png)参考图均为虚构数据，不能用于真实报告。
- 真实输入遵循[数据格式](report-data.schema.json)。预检、构建与验收的输入和可选参数 `--todos`、`--account-info` 应保持一致。把输入、临时文件与输出放在仓库外独立的私有目录。
- 网页内含裁剪字体，体积上限 4 MiB。若缺少 fonttools，可仅在构建时显式添加 `--system-fonts` 使用本机字体。不要内嵌整套字体或截断事实。`--logo` 可指定自有标识文件。
- 使用 `--scores` 可把完整的四维汇总单独写到私有路径。网页只保留字母填色所需的数值，引用编号会重新分配。请检查要展示的来源标题、摘录、原话和姓名，脚本不会自动替你识别文字里的隐私。
- 默认输出离线网页、同名 `-images` 目录和 `-bundle.zip`。压缩包只含网页、独立分享卡、开场和六章截图，共九个文件。截图是初始视图，展开、换句和换色需在浏览器中打开网页。

## 内容与模板

- [记录与发言人](context-review.md)、[四维复核](speaker-and-personality.md)、[选句与整理](voice-editing.md)决定哪些内容可以用于个人回顾。
- [章节细则](chapters.md)、[话题分类](topics.md)、[统计呈现](statistics-contract.md)说明六章分工和数据口径。
- [视觉规范](frontend-spec.md)和[分享模板](share-templates.md)定义显示与导出。切换配色时保留选句，切换原话时保留月相。静态预览器只展示摘要。浏览器中如需保存可使用页面的下载或打印功能。
- 默认 [Moonix 标识](../assets/brand/README.md)保留原轮廓，权利归原权利人。内嵌字体附带 [OFL 许可](../assets/fonts/OFL.txt)。
- 随包 `assets/canon.mp3` 为帕赫贝尔《D 大调卡农》的自编钢琴节选，约 80 秒，以 FluidSynth 和 TimGM6mb 钢琴音色渲染。文件内嵌，页首音符可暂停或继续播放。浏览器可能要求先点按页面。

## 检查

每份报告需预检、生成、验收并查看实际成品。修改渲染、统计或交互逻辑后，在虚构数据上运行以下回归检查。

```bash
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/check_frontend.py
python scripts/check_scenarios.py
python scripts/check_interactive.py
python scripts/check_resilience.py
python scripts/check_completion.py
python scripts/check_save.py
python scripts/check_nav.py
python scripts/check_fill.py
python scripts/check_letter.py
python scripts/check_moon.py
python scripts/check_music.py /tmp/moonix-demo.html
```

浏览器检查使用 Chromium，覆盖范围见[测试说明](test-coverage.md)。若有意更改默认视觉，请同步更新资源清单和规范，只用虚构数据运行 `python scripts/check_frontend.py --update-reference`。不要将个人报告、转写、真实截图、待办、账号或授权材料提交到仓库。

# Moonix Wrapped

**听见过去的自己。**

你录得最久的那次会议，大家在聊什么？当时随口提的那个想法，后来怎么样了？

Moonix Wrapped 把你的录音和随记做成一份个人会议回顾。你能看到自己习惯怎么提问、哪些话题反复出现，还能翻到那些一看就知道是你说的话。

<p align="center">
  <img src="skills/moonix-wrapped/examples/share-card.png" width="460" alt="虚构的会议人格分享卡，爱从终点倒推的提问者说「要不我们从最后一步倒推？」">
</p>

[看手机版示例](skills/moonix-wrapped/examples/reference-mobile.png) · [看电脑版示例](skills/moonix-wrapped/examples/reference-desktop.png)（均为虚构内容）

## 怎么生成我的回顾？

**1. 安装 Moonix Wrapped**

打开 Codex 等支持安装 Skill 的 AI 助手，把下面这段话发给它。

```text
请帮我安装 Moonix Wrapped。
https://github.com/IceyOrange/moonix-wrapped/tree/main/skills/moonix-wrapped
```

**2. 选择记录来源**

新开一个对话，告诉助手用哪些记录。**Moonix MCP 是可选的。** 如果你还没选来源，助手又没检测到可用的 Moonix MCP 连接，它会先问你是否要连接，等你同意后再配置。

- **已有导出文件**。无论用哪款录音产品，都可以在私密对话里提供导出。尽量附上日期和带发言人标记的原文。只有摘要时可能无法生成会议人格卡。
- **已连接录音产品**。告诉助手使用 Moonix 或其他录音产品已授权的连接，直接进入第 3 步。
- **首次连接 Moonix**。想让助手直接读取 Moonix 里的记录，可以把下面这段话发给它。

```text
请帮我连接 Moonix MCP 服务 https://api.moonix.cn/mcp
配置好后，请在浏览器里打开授权页面，让我自己登录并授权。
如果无法自动打开浏览器，请把授权链接发给我。
授权成功后，请告诉我这个 MCP 能做什么。
```

**3. 选一段时间**

把下面这句话发给助手。想看最近的变化，也可以把「今年」换成「最近三个月」。

```text
用 Moonix Wrapped 帮我回顾今年的会议，挑几句我说过的话，做一张分享卡。
```

## 怎么看，怎么分享？

下载回顾网页，用浏览器打开，离线也能看。翻到「分享给我的好朋友」，可以换一句原话、选个颜色，再保存卡片。

**完整回顾里有会议原文摘录，建议自己留存。** 发给朋友前，先看一眼卡片上的名字和引语。

[手动安装与开发指南](skills/moonix-wrapped/references/guide.md)

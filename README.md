
<div align="center">

![:name](https://count.getloli.com/@cyuunibyou_emotebox?name=cyuunibyou_emotebox&theme=minecraft&padding=6&offset=0&align=top&scale=1&pixelated=1&darkmode=auto)

# cyuunibyou_emotebox

_✨ [astrbot](https://github.com/AstrBotDevs/AstrBot) 表情盒 ✨_  

[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![AstrBot](https://img.shields.io/badge/AstrBot-3.4%2B-orange.svg)](https://github.com/Soulter/AstrBot)
[![GitHub](https://img.shields.io/badge/作者-cyuunibyou-blue)](#)

</div>

## 🤝 介绍

基于 AstrBot 官方插件 [图库管理器 (astrbot_plugin_gallery)](https://github.com/Zhalslar/astrbot_plugin_gallery) 的独立 fork。插件 ID 为 `cyuunibyou_emotebox`，数据目录与原版完全隔离，**请勿与原版同时启用**。

**主要改进：**

- **修复 Linux / Docker 存图失败**：优先读取本地 temp 路径，不再仅依赖 URL 下载
- **引用存图**：支持引用（回复）一条带图片的消息后直接 `/存图`，无需转发或重新上传
- **随机表情**：新增 `/随机表情`，支持从全部或指定图库随机发表情
- **存图黑名单**：即使开放公共图库存图权限，也可禁止向指定图库存图
- **文档优化**：修正命令说明（如 `/看图`），移除未实现功能描述

## ✨ 最近更新

- 新增引用存图：回复带图片的消息后发送 `/存图` 即可保存该图片
- 修复原版在 Linux 服务器上 `/存图` 失败的问题
- 插件 ID 为 `cyuunibyou_emotebox`，与原版完全区分
- 新增随机表情、存图黑名单

## 📦 安装

> **注意：** 请勿从插件市场安装原版 `astrbot_plugin_gallery`，两者不要同时启用。

将本仓库放到 AstrBot 插件目录，**文件夹名必须为** `cyuunibyou_emotebox`：

```bash
cd /AstrBot/data/plugins
mv astrbot_plugin_gallery-main cyuunibyou_emotebox
# 控制台重启 AstrBot
```
## ⚙️ 配置

### 插件配置

请在 astrbot 面板配置：插件管理 -> **cyuunibyou_emotebox** -> 操作 -> 插件配置

### Docker 部署配置

如果您是 Docker 部署，请务必将消息平台容器和AstrBot挂载容器到同一个文件夹，否则消息平台将无法解析文件路径。

示例挂载方式(NapCat)：

- 对 **AstrBot**：`/vol3/1000/dockerSharedFolder -> /app/sharedFolder`
- 对 **NapCat**：`/vol3/1000/dockerSharedFolder -> /app/sharedFolder`

## ⌨️ 使用说明

### 技巧

- 图片存储目录：`data/plugins_data/cyuunibyou_emotebox`
  
- 你可以自行创建子文件夹后将你的图片拖入，插件初始化时会自动加载这个子文件作为一个图库，子文件夹名作为这个图库的触发词，文件里的图片名也会自动格式化成插件需要的格式。
  
- 可以在配置中打开自动收集图片功能，这在插件前期是非常好用的功能，能帮你快速组建图库
- 每个用户都对应着一个专属图库，专属图库在用户存入第一张图片时会自动创建，密码为用户对应的ID（如Q号），你可以鼓励、引导用户使用自己的专属图库。
- 专属图库只有图库主人或者bot管理员可以访问，公共图库的权限可在插件配置面板中配置
- 存图时会自动检测重复图片，相同内容不会重复添加
- 新建的图库会默认打开压缩开关，可有效减少图库的存储占用大小，也能让表情包在QQ中以小图显示，但对于一些图库压缩可能并不是一件好事（比如壁纸图库），此时你可以用 `/压缩` 命令关掉压缩
- 图库标签匹配发图可在插件配置的「自动发表情配置」中调整，无需额外命令

### 命令表

`/图库帮助` - 查看以下的帮助菜单(标有s表示可输入多个,空格隔开参数,图库名皆可用@某人代替)

| 命令 | 描述 | 示例用法 |
|------|------|----------|
| `/设置标签 <图库名> <标签s>` | 设置图库标签（管理员） | `/设置标签 图库A 猫 可爱` |
| `/设置容量 <图库名> <容量>` | 设置指定图库的容量上限（管理员） | `/设置容量 图库A 100` |
| `/压缩 <图库名s> <开/关>` | 打开或关闭指定图库的压缩开关（管理员） | `/压缩 图库A 关` |
| `/存图 <图库名> <序号>` | 存图到指定图库，序号指定时会替换掉原图，图库名不填则默认自己昵称，也可 @他人作为图库名 | `/存图 图库A` 或 `/存图 图库A 1`|
| `(引用图片)/存图 <图库名> <序号>` | 引用（回复）一条带图片的消息后发送命令，直接存入被引用的图片 | 回复图片 + `/存图 图库A` |
| `/删图 <图库名> <序号s>` | 删除指定图库中的图片，序号不指定表示删除整个图库 | `/删图 图库A 1 2` 或 `/删图 图库A` |
| `/看图 <序号s/图库名>` | 查看指定图库中的图片，序号指定时查看单张图片 | `/看图 图库A` 或 `/看图 1` |
| `/随机表情` | 从所有可访问图库随机发表情 | `/随机表情` |
| `/随机表情 <图库名>` | 从指定图库随机发表情 | `/随机表情 图库A` |
| `/图库列表` | 查看所有图库（管理员） | `/图库列表` |
| `/图库详情 <图库名s>` | 查看指定图库的详细信息 | `/图库详情 图库A` |
| `/(引用图片)/路径 <图库名s>` | 查看指定图片的路径，需指定在哪个图库查找 | `/(引用图片)/路径 图库A` |
| `/(引用图片)/解析` | 解析图片的信息 | `/(引用图片)/解析` |
| `/上传图库 <图库名s>` | 将图库打包成ZIP上传(仅aiocqhttp) | `/上传图库 图库A` |
| `(引用ZIP)/下载图库 <图库名>` | 下载ZIP重命名后加载为图库 | `/下载图库 新名` |


### 示例图（可以直接指定图库名，也可以直接@群友）

![b00a0155936cbee94980aaf7b6a4de4](https://github.com/user-attachments/assets/f47189f6-eb87-4a7f-98e9-e8661aab29e5)

## ⌨️ 配置

请前往插件配置面板进行配置

## 👥 贡献指南

- 🌟 Star 这个项目！（点右上角的星星，感谢支持！）
- 🐛 提交 Issue 报告问题
- 💡 提出新功能建议
- 🔧 提交 Pull Request 改进代码

## 📌 注意事项

- 本插件为 fork 版本，与原版 [Zhalslar/astrbot_plugin_gallery](https://github.com/Zhalslar/astrbot_plugin_gallery) 数据不互通
- 若已安装原版插件，请先禁用或卸载原版，再启用本插件

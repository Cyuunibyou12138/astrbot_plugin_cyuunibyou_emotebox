
import io
import os
import re

import aiohttp
from PIL import Image as PILImage

from astrbot import logger
from astrbot.core.message.components import At, Image, Reply
from astrbot.core.platform.astr_message_event import AstrMessageEvent

HELP_TEXT = (
    "【图库帮助】(标有s表示可输入多个,空格隔开参数,图库名皆可用@某人代替)\n\n"
    "设置标签 <图库名> <标签s> - 设置图库标签(管理员)\n\n"
    "设置容量 <图库名> <容量> - 设置指定图库的容量上限(管理员)\n\n"
    "压缩 <图库名s> <开/关> - 打开或关闭指定图库的压缩开关(管理员)\n\n"
    "存图 <图库名> <序号> - 存图到指定图库，序号指定时会替换掉原图，图库名不填则默认自己昵称，可也@他人作为图库名\n\n"
    "(引用图片)/存图 <图库名> <序号> - 引用（回复）一条带图片的消息即可存入该图片\n\n"
    "删图 <图库名> <序号s> - 删除指定图库中的图片，序号不指定表示删除整个图库\n\n"
    "看图 <图库名> - 分页查看图库，默认第 1 页（每页数量见插件配置）\n\n"
    "看图 <图库名> <第N页> - 查看指定页，例如：看图 meme图 第2页\n\n"
    "看图 <图库名> <序号s> - 查看单张图片，例如：看图 meme图 101\n\n"
    "随机表情 - 从所有可访问图库随机发表情\n\n"
    "随机表情 <图库名> - 从指定图库随机发表情\n\n"
    "图库列表 - 查看所有图库(管理员)\n\n"
    "图库详情 <图库名s> - 查看指定图库的详细信息\n\n"
    "(引用图片)/路径 <图库名s> - 查看指定图片的路径，需指定在哪个图库查找\n\n"
    "(引用图片)/解析 - 解析图片的信息\n\n"
    "上传图库 <图库名s> - 将图库打包成ZIP上传(仅aiocqhttp)\n\n"
    "(引用ZIP)下载图库 <图库名> - 下载ZIP重命名后加载为图库"
)

def get_dirs(path: str) ->  list[str]:
    """
    获取指定目录下的所有子目录路径（不包括文件）
    """
    directories = []
    with os.scandir(path) as entries:
        for entry in entries:
            if entry.is_dir():
                directories.append(entry.path)
    return directories


async def download_file(url: str) -> bytes | None:
    """下载图片"""
    url = url.replace("https://", "http://")
    try:
        async with aiohttp.ClientSession() as client:
            response = await client.get(url)
            img_bytes = await response.read()
            return img_bytes
    except Exception as e:
        logger.error(f"图片下载失败: {e}")


async def get_nickname(event: AstrMessageEvent, target_id: str):
    """从消息平台获取参数"""
    if event.get_platform_name() == "aiocqhttp":
        from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
            AiocqhttpMessageEvent,
        )

        try:
            assert isinstance(event, AiocqhttpMessageEvent)
            client = event.bot
            user_info = await client.get_stranger_info(user_id=int(target_id))
            return user_info.get("nickname") or f"{target_id}"
        except Exception as e:
            logger.warning(f"获取昵称失败({target_id}): {e}")
            return f"{target_id}"
    # TODO 适配更多消息平台
    return f"{target_id}"


async def read_image_source(source: str | None) -> bytes | None:
    """从 url / file:// / 本地路径读取图片字节"""
    if not source:
        return None
    if source.startswith(("http://", "https://")):
        return await download_file(source)
    if source.startswith("file://"):
        source = source[7:]
    if os.path.exists(source):
        with open(source, "rb") as f:
            return f.read()
    return None


async def get_reply_raw_chain(
    event: AstrMessageEvent, reply_seg: Reply
) -> list[dict]:
    """通过平台接口拉取被引用消息的原始消息链（目前支持 aiocqhttp）"""
    bot = getattr(event, "bot", None)
    message_id = getattr(reply_seg, "id", None)
    if not bot or not hasattr(bot, "call_action") or not message_id:
        return []
    try:
        message_id = int(str(message_id))
    except (TypeError, ValueError):
        return []
    try:
        ret = await bot.call_action("get_msg", message_id=message_id)
    except Exception as e:
        logger.debug(f"获取被引用消息失败({message_id}): {e}")
        return []
    message = (ret or {}).get("message")
    if not isinstance(message, list):
        return []
    return [seg for seg in message if isinstance(seg, dict)]


async def get_image(
    event: AstrMessageEvent, reply: bool = True, get_url: bool = False
) -> bytes | str | None:
    """获取图片（优先取被引用消息中的图片）"""

    async def _read_image_seg(seg: Image) -> bytes | str | None:
        if get_url:
            return seg.url or seg.file or seg.path

        # 1. 优先用 AstrBot 官方接口（兼容 temp 本地路径）
        try:
            file_path = await seg.convert_to_file_path()
            if file_path and os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    return f.read()
        except Exception as e:
            logger.error(f"convert_to_file_path 失败: {e}")

        # 2. 回退：逐个尝试 url / file / path
        for candidate in (seg.url, seg.file, seg.path):
            if candidate and (result := await read_image_source(str(candidate))):
                return result

        return None

    async def _read_raw_seg(seg: dict) -> bytes | str | None:
        """处理平台接口返回的原始消息段（如 aiocqhttp 的 get_msg 结果）"""
        data = seg.get("data") or {}
        for candidate in (data.get("url"), data.get("file"), data.get("path")):
            if not isinstance(candidate, str) or not candidate:
                continue
            if get_url:
                if candidate.startswith(("http://", "https://")):
                    return candidate
                continue
            if result := await read_image_source(candidate):
                return result
        return None

    chain = event.get_messages()

    # 1. 遍历引用消息
    if reply:
        reply_seg = next((seg for seg in chain if isinstance(seg, Reply)), None)
        if reply_seg:
            reply_chain = getattr(reply_seg, "chain", None) or []
            if hasattr(reply_chain, "chain"):  # 兼容 MessageChain 对象
                reply_chain = reply_chain.chain
            for seg in reply_chain:
                if isinstance(seg, Image):
                    if result := await _read_image_seg(seg):
                        return result
            # 组件链中没有图片（部分平台不会填充 reply.chain）时回退到平台接口
            for seg in await get_reply_raw_chain(event, reply_seg):
                if seg.get("type") != "image":
                    continue
                if result := await _read_raw_seg(seg):
                    return result

    # 2. 遍历原始消息
    for seg in chain:
        if isinstance(seg, Image):
            if result := await _read_image_seg(seg):
                return result
    return None

def filter_text(text: str, max_length: int = 128) -> str:
    """过滤字符，只保留中文、数字和字母, 并截短非数字字符串"""
    f_str = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", "", text)
    return f_str if f_str.isdigit() else f_str[:max_length]


# 「第2页」「2页」「第 2 頁」都算页码
PAGE_PATTERN = re.compile(r"第?\s*(\d+)\s*[页頁]")


def split_seq(name: str) -> int | None:
    """取文件名里的序号（图库名_序号_作者.ext）；旧图没有该格式时返回 None。"""
    parts = name.split("_")
    if len(parts) > 1 and parts[1].isdigit():
        return int(parts[1])
    return None


def name_sort_key(name: str) -> tuple:
    """排序键：带序号的按序号排在前，不带序号的按文件名排在后（不依赖文件名格式）。"""
    seq = split_seq(name)
    if seq is None:
        return (1, 0, name)
    return (0, seq, name)


async def get_args(event: AstrMessageEvent):
        """获取参数"""
        # 初始化默认值
        sender_id = filter_text(event.get_sender_id())
        sender_name = filter_text(event.get_sender_name())

        # 解析消息文本
        raw = event.message_str.strip()

        # 先摘出「第2页 / 2页 / 第 2 頁」这类页码，避免它被当成图库名或图片序号
        page: int | None = None
        page_match = PAGE_PATTERN.search(raw)
        if page_match:
            page = int(page_match.group(1))
            raw = raw[: page_match.start()] + " " + raw[page_match.end() :]

        args = raw.split()[1:]
        texts: list[str] = []
        numbers: list[int] = []
        at_names: list[str] = []

        for arg in args:
            if arg.isdigit():
                num = int(arg)
                if 0 < num < 10000:
                    numbers.append(num)  # 满足条件的数字加入 indexs
                else:
                    texts.append(arg)  # 不满足条件的数字加入 texts
            else:  # 如果是文本
                if filtered_arg := filter_text(arg):
                    if arg.startswith("@"):
                        at_names.append(filtered_arg)
                    else:
                        texts.append(filtered_arg)


        # 获取消息链
        chain = event.get_messages().copy()

        # 去除开头的Reply和At
        while chain and (
            isinstance(chain[0], Reply) or isinstance(chain[0], At)
        ):
            chain.pop(0)

        # 获取@列表
        at_ids = [str(seg.qq) for seg in chain if isinstance(seg, At)]

        # 获取回复信息
        reply_seg = next(
            (seg for seg in event.get_messages() if isinstance(seg, Reply)), None
        )
        reply_name = (
            filter_text(await get_nickname(event, str(reply_seg.sender_id)))
            if reply_seg
            else None
        )
        names = at_ids or texts or [sender_id]
        labels = [
            name for name in (at_names, reply_name, sender_name, sender_id) if name
        ]

        # 返回参数字典
        return {
            "texts": texts,
            "numbers": numbers or [0],
            "names": names,
            "labels": labels,
            "page": page,
        }


def compress_image(image: bytes, max_size: int = 512) -> bytes | None:
    """压缩图片"""
    try:
        with PILImage.open(io.BytesIO(image)) as img:
            # GIF 不压缩
            if img.format == "GIF":
                return image
            # 尺寸不超过 max_size，不压缩
            if img.width <= max_size and img.height <= max_size:
                return image
            # 执行压缩
            img.thumbnail((max_size, max_size), PILImage.Resampling.LANCZOS)
            output = io.BytesIO()
            img.save(output, format=img.format)
            return output.getvalue()
    except Exception as e:
        logger.error(f"压缩图片失败：{e}")
        return None


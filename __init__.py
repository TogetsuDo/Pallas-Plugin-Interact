from nonebot.plugin import PluginMetadata

from pallas.api.commands import (
    bind_alias_handlers,
    command_perm_list,
    command_perm_row,
    message_command,
)
from pallas.api.metadata import (
    PLUGIN_HOMEPAGE,
    PLUGIN_MENU_TEMPLATE,
    SCENE_AUTO,
    SCENE_BOTH,
    SCENE_GROUP,
    join_usage,
    knowledge_source_row,
    usage_line,
)
from pallas.api.platform import llm_command_tool_row

from . import notices as _notices  # noqa: F401
from .handlers import handle_praise

PLUGIN_ID = "interact"

__plugin_meta__ = PluginMetadata(
    name="牛牛互动",
    description="名片点赞、戳一戳回图、群主头衔与刷屏管理。",
    usage=join_usage(
        usage_line("牛牛赞我 / 赞我 / 牛牛点赞", "给发送者名片点赞"),
        usage_line("/群头衔@成员 头衔", "群主牛牛设置专属头衔"),
        usage_line("刷屏管理", "管理员开启后，随机禁言刷屏成员"),
    ),
    type="application",
    homepage=PLUGIN_HOMEPAGE,
    supported_adapters={"~onebot.v11"},
    extra={
        "help_tag": "chat",
        "version": "0.1.10",
        "menu_template": PLUGIN_MENU_TEMPLATE,
        "command_permissions": command_perm_list(
            command_perm_row(f"{PLUGIN_ID}.praise", "牛牛赞我", "everyone"),
            command_perm_row(f"{PLUGIN_ID}.set_title", "/群头衔", "group_moderator"),
        ),
        "llm_tools": [
            llm_command_tool_row(
                name="interact.praise",
                command_id=f"{PLUGIN_ID}.praise",
                description="给发送者名片点赞。用户说赞我、点赞时使用。",
                parameters={"type": "object", "properties": {}},
                command_template="牛牛赞我",
                hints=["赞我", "点赞", "给我点赞", "名片点赞"],
            ),
        ],
        "menu_data": [
            {
                "func": "名片点赞",
                "trigger_method": "on_command",
                "trigger_scene": SCENE_BOTH,
                "trigger_condition": "牛牛赞我、赞我、牛牛点赞",
                "command_permission": f"{PLUGIN_ID}.praise",
                "brief_des": "调用 QQ 名片点赞",
                "detail_des": "需先和牛牛成为好友。",
            },
            {
                "func": "设置群头衔",
                "trigger_method": "on_message",
                "trigger_scene": SCENE_GROUP,
                "trigger_condition": "/群头衔@某人 头衔 或 /群头衔 头衔",
                "command_permission": f"{PLUGIN_ID}.set_title",
                "brief_des": "设置专属头衔",
                "detail_des": "发送者须为群管或群主，且需要本群群主的牛牛账号来处理。",
            },
            {
                "func": "戳一戳回图",
                "trigger_method": "on_notice",
                "trigger_scene": SCENE_AUTO,
                "trigger_condition": "群内戳牛牛",
                "brief_des": "随机回复图片",
                "detail_des": "管理员开启并对本群生效后，戳牛牛会随机回一张图。",
            },
            {
                "func": "刷屏管理",
                "trigger_method": "on_message",
                "trigger_scene": SCENE_GROUP,
                "trigger_condition": "群成员短时间连续发送多条消息",
                "brief_des": "随机禁言刷屏成员",
                "detail_des": "管理员开启后，短时间连续刷屏的普通成员会被随机禁言；群管和群主不受影响。",
            },
        ],
        "knowledge_sources": [
            knowledge_source_row(
                source_id="interact.faq",
                title="牛牛互动说明",
                description="名片点赞、戳一戳、群头衔与刷屏管理",
                chunks=[
                    {
                        "title": "名片点赞",
                        "content": (
                            "发送「牛牛赞我」「赞我」或「牛牛点赞」可为发送者 QQ 名片点赞；需先和牛牛成为好友。"
                        ),
                        "keywords": "赞我,点赞,名片,牛牛赞我",
                    },
                    {
                        "title": "设置群头衔",
                        "content": (
                            "群内发送「/群头衔@某人 头衔」或「/群头衔 头衔」设置专属头衔；"
                            "发送者须为群管或群主，且需要本群群主的牛牛账号来处理。"
                        ),
                        "keywords": "群头衔,头衔,专属,设置",
                    },
                    {
                        "title": "戳一戳回图",
                        "content": "在管理员开启的群里，戳牛牛会随机回复一张图。",
                        "keywords": "戳一戳,回图,戳牛牛,图片",
                    },
                    {
                        "title": "刷屏管理",
                        "content": (
                            "管理员开启后，短时间连续刷屏的普通成员会被随机禁言；群管和群主不受影响。"
                        ),
                        "keywords": "刷屏,禁言,群管理,随机禁言",
                    },
                ],
            ),
        ],
    },
)

praise_cmd = message_command(
    f"{PLUGIN_ID}.praise",
    "牛牛赞我",
    aliases=("赞我", "牛牛点赞"),
    scene="both",
    cd_sec=0,
    priority=5,
    block=True,
)

bind_alias_handlers(praise_cmd, handle_praise)

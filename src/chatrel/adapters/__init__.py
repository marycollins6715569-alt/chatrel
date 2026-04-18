"""Adapters convert platform-specific exports to ChatRel's canonical schema.

Available:
  * ``wechat``   — documentation for preparing WeChat exports
  * ``telegram`` — convert Telegram's ``result.json``
  * ``generic``  — simple CSV / JSON fallback

Every adapter's ``to_chat()`` returns a :class:`chatrel.schema.Chat`.
"""

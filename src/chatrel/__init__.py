"""ChatRel — apply 7 psychology frameworks to a chat history.

Quick start:
    from chatrel import load_chat, run_all
    chat = load_chat("chat.json")
    run_all(chat, output_dir="./output")

Or from CLI:
    chatrel sample --out sample.json
    chatrel analyze sample.json --out ./output
    chatrel report ./output
"""
from chatrel.schema import Chat, Message, load_chat, save_chat  # noqa: F401

__version__ = "0.1.0"
__all__ = ["Chat", "Message", "load_chat", "save_chat", "__version__"]

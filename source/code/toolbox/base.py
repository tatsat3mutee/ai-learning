"""Reuse the agent from the previous chapter: its Tool, execute and demo project."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "agent_loop"))
from types_ import Call, Result          # noqa: E402,F401
from tools import Tool, execute, clip    # noqa: E402,F401
from demo_repo import make_repo          # noqa: E402,F401
from tools import coding_tools as coding_tools_for   # noqa: E402,F401

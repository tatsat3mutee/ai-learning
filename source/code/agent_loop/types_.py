"""The three shapes that pass between the model, the loop and the tools."""
from dataclasses import dataclass, field

@dataclass
class Call:                 # the model asks for one tool
    id: str
    name: str
    args: dict

@dataclass
class Reply:                # one answer from the model
    text: str = ""
    calls: list = field(default_factory=list)
    stop: str = "end"       # "end", "tools" or "length" (cut off)
    tokens_in: int = 0
    tokens_out: int = 0

@dataclass
class Result:               # what a tool gives back
    text: str
    is_error: bool = False

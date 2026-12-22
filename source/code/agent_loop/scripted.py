"""A stand-in for the model: it plays back replies we wrote by hand."""
import json
from types_ import Reply

def rough_tokens(obj):
    return len(json.dumps(obj, default=vars)) // 4      # about 4 characters per token

class ScriptedModel:
    def __init__(self, replies, repeat_last=False):
        self.replies, self.repeat_last, self.n = replies, repeat_last, 0

    def __call__(self, messages, tools):
        i = min(self.n, len(self.replies) - 1) if self.repeat_last else self.n
        self.n += 1
        r = self.replies[i]
        return Reply(r.text, r.calls, r.stop,
                     tokens_in=rough_tokens(messages) + rough_tokens(tools),
                     tokens_out=rough_tokens([r.text, r.calls]))

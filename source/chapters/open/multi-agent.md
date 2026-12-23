One agent writes, one reviews, one tests, one documents, one plans. It sounds like a team. Suppose each does its part right 95% of the time. How often does the whole team succeed?

## More agents, more ways to fail

If each step depends on the one before, the chances multiply.

@code open/multi-agent.py#lines:1-99 multi-agent.py: try it yourself

@run open/multi-agent.py

Five good agents in a row succeed about three times in four, and ten only six times in ten. Adding agents made the system *worse*. What rescues it is the last column: a check after each step and a second try. This assumes the check itself is reliable, such as running the tests.

That gives you the rule for this chapter. **Add a check before you add an agent.** Then use the simplest arrangement that works. We go through the arrangements from simple to complex, and look at real systems where the extra agents earned their place.

The policy says 30 days. The assistant found the right page, read it, and told the customer 60. It sounded completely sure.

Finding the page is half the job. This chapter is the other half: making the answer stick to it.

## Catch the invented number

The simplest useful check takes one line. Every number in the answer must appear in the source.

@code open/grounding.py#lines:1-99 grounding.py: try it yourself

@run open/grounding.py

The third answer is the interesting one. Its first half is right, so a quick reader would approve it. The "2 days" was invented. Invented details usually look like this: small, plausible and attached to something true.

This check is crude. It misses wrong words, and it would reject "a month" for 30 days. The chapter builds better ones: answers that quote their source, code that verifies the quotes, a second try when the search failed, and an honest "I don't know" when the answer isn't there.

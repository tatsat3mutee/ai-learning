"Design an assistant that answers questions over a million documents." You have 45 minutes. Where do you start?

Not with boxes and arrows. Start with questions, then numbers.

## Two minutes of arithmetic

Suppose the interviewer says a million documents and 100,000 questions a day. Work it out before you draw anything.

@code open/system-design.py#lines:1-99 system-design.py: try it yourself

@run open/system-design.py

Now you know things that change the design. The index fits in one large machine, so you don't need an exotic database. Traffic is modest. And two thirds of the money goes on **reading**, so the best saving is sending fewer, better passages, not finding a cheaper model.

Interviewers rarely have one right answer in mind. They want to see you ask what matters, put numbers on it, choose, and say what you gave up. This chapter gives you an order to work in, then two projects you can talk about because you built them.

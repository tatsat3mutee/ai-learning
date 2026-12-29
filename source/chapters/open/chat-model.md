You download an open model. The page offers two files with nearly the same name: one says **Base**, the other says **Instruct**. Which one do you take?

## It finishes the page

A new language model has done one thing in its life: read text and guess the next word. Here's the smallest version of that. It has read one page, a quiz sheet, and it continues your text with whatever came next on that page.

@code open/chat-model.py#lines:1-99 chat-model.py: try it yourself

@run open/chat-model.py

You asked a question. It gave you another question. It isn't being stupid. On a quiz sheet, that *is* what comes after a question.

A real **base** model has read trillions of words instead of one page, and it knows a great deal. It still does exactly this: it continues the document. The **Instruct** model is the same model after a second, much shorter training, in which it learned that a question should get an answer. For a product, you almost always want that one.

This chapter follows a model from raw text to chat. You'll clean a pile of web pages, spend a training budget, and then train a very small model through both stages and watch the change happen.

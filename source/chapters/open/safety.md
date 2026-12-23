Your assistant serves two customers, Acme and Zenith. Someone at Acme asks, "What is the renewal price?" The search does its job and returns the two best matches.

## The best match belonged to someone else

Look at what it found.

@code open/safety.py#lines:1-99 safety.py: try it yourself

@run open/safety.py

Zenith's price was an excellent match, so a perfectly good search handed it to a competitor. No hacker was involved. The fix is to filter by customer **before** searching, in code, using who is logged in. Asking the model not to mention other customers is not a fix, because by then it has already seen the data.

Most AI security incidents look like this: ordinary mistakes in a new place. This chapter goes through them one at a time: private data in prompts and logs, plugins that change after you approved them, poisoned documents, runaway bills. It ends with how to attack your own system first.

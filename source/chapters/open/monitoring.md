On Monday you release a small change. By Friday the share of good answers has slipped from 93% to 89%. Nothing crashed and the logs are clean. Is that a bad week, or did something break?

## The average that hid a disaster

Split the same numbers by language.

@code open/monitoring.py#lines:1-99 monitoring.py: try it yourself

@run open/monitoring.py

For nine users in ten, nothing changed. For everyone writing in Hindi, the product stopped working. The average turned a disaster for one group into a small dip for all.

No error was logged, because nothing failed in the usual sense. The model answered every question, badly. That's what makes AI systems different to run, and it's the subject of this chapter: record what happened in every run, compare before and after a release, split by group, and try new versions on a few users before everyone.

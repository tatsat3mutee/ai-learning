Your assistant works. You fix a small bug, press "deploy" at two in the afternoon, and the dashboard stays green. Ten minutes later support calls: people's answers stopped in the middle of a sentence.

## Nobody was finished reading

A normal web page is served in a fraction of a second. An AI answer flows for ten, thirty, ninety seconds. When the old version is replaced, dozens of people are still in the middle of one.

@code open/shipping.py#lines:1-99 shipping.py: try it yourself

@run open/shipping.py

Kubernetes, which runs most services of this kind, asks the old copy to stop and waits 30 seconds by default. After that it pulls the plug. For a web shop that's generous. Here it cuts off one person in four.

That's the theme of this chapter. **An AI service is an ordinary web service with a few unusual habits:** its answers are long, its behaviour depends on more than its code, it mostly waits for something else, and starting it can take minutes. The tools are the ones you know, Docker and Kubernetes. The default settings are what will hurt you.

We build a small service that leaves politely, put it in a container, write its deployment file, and check that file for the mistakes nearly everyone makes.

Your dashboard says the average wait is one second. A customer says your product is unusable. Who is right?

## Both are right

Here are 1,000 waits from one busy hour.

@code open/serving.py#lines:1-99 serving.py: try it yourself

@run open/serving.py

Half of the people waited 0.6 seconds. A few waited more than ten, and the average of one second describes neither group. Nobody writes to support about the average. They write about the worst ones.

That's why serving is measured with **percentiles**. The p99 is the wait that 99 people in 100 stay under. This chapter defines the few numbers that match what users feel, builds a small benchmark to measure them, and uses it to choose a serving engine or to decide that an API is the better deal.

# Questions for the professor

<Project name>. Delivery: <date>.
Next to each question is what we assume. **The model uses these assumptions until the professor answers.**
Page for the meeting (with an answer field per question): `questions-page.html`.

Why these questions matter: <one or two sentences with the hand calculation that shows which answers change the result.
Example: "with arrivals every 30 s and 25 s per item the machine is busy 83 %; question 1 decides if the queue can block the source.">

How to use this page:
- One question per gap or contradiction in the statement. Quote the statement and give the page.
- Each assumption is a row of the global table `Assumptions` in the model (the row name is in brackets).
- When an answer arrives: write it under the question, change the row in `build_model.py`, build, validate.
- Do not delete a question. Mark it answered (with who answered and the date) or "dropped".

## Data that the model needs

1. **Buffer size.** How many items fit in the queue before the machine? (p. 2: "items wait in a queue", no size)
   *Assumption [QUEUE_CAPACITY]: 1 000, so it never fills. We also run 5 (sensitivity scenario `small_buffer`).*
   Answer: <who, date: answer>

2. **Warm-up.** Does the line start empty? Do we measure from time 0? (statement: no start state)
   *Assumption [WARMUP_H]: it starts empty; we measure after 1 h.*
   Answer:

## Contradictions in the statement

3. **<Figure n against the text.>** <What each one says, with pages.>
   *Assumption [<ROW>]: the text is right: <value>.*
   Answer:

## Results the statement asks for

4. **<Unit of a result.>** <For example: throughput per hour, per week or as % of capacity?>
   *Assumption: <what the results README uses>.*
   Answer:

## Delivery

5. **What to hand in.** <One model or base + improved? Which file names?>
   *Assumption: <files>.*
   Answer:

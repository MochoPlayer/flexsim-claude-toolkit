# The assumptions page

A statement never gives every number a simulation needs. Some numbers are missing, some figures contradict the text,
and the unit of a result is often not clear. The assumptions page makes each gap visible, gives it a value the model
can use now, and keeps the answer when it comes.

## Why

- **The model can start now.** You do not wait for the professor. Every gap has an assumption, and the model uses it.
- **Nothing is hidden.** A reader sees which numbers come from the statement and which are your choice.
- **Answers are cheap.** Each assumption is one row of the model's `Assumptions` table. An answer changes one row;
  you build and validate again.
- **The meeting is short.** You bring a list, ordered by how much each answer changes the result, with an answer
  field per question.
- **The defence is easier.** "Why a buffer of 1 000?" → "Question 1: the statement gives no size; we assumed
  1 000 and tested 5: the throughput changes, so we asked first."

## How

1. Ask the assistant to read the statement and list every number the model needs: times, distances, capacities,
   costs, shifts, start state, run length, what to measure.
2. For each number, mark the source: the statement (page), or "missing", or "contradiction".
3. Write one question per missing or contradicting number. For each one:
   - **Question**: short, one thing. "How many items fit in the queue before the machine?"
   - **Source**: the page and the quote. "p. 2: 'items wait in a queue', no size".
   - **Assumption**: the value the model uses, and the row name. "*Assumption [QUEUE_CAPACITY]: 1 000. We also test 5.*"
   - **Answer**: empty until someone answers. Then: who, date, answer.
4. Put a short hand calculation at the top: which questions can change the main result. Ask those first.
5. Make the page for the meeting: `questions-page.html` (one card per question, answer field, who, date, note;
   "Save" downloads the page with the answers).
6. Do not delete questions. Mark them answered or dropped.

## Kinds of questions that came up

| Kind | Example |
|---|---|
| Missing time | a setup or transfer time named in the text but not given |
| Missing distance | a layout drawing without dimensions; a speed is given, so distance matters |
| Missing capacity | no buffer size; no number of containers |
| Contradiction | a figure and the text give two different times for the same step |
| Unit of a result | cycle time per item, per lot or per product? throughput per hour or per week? |
| Cost rule | is a shared resource charged for busy time or for all the time? |
| Run length | simulate one week of demand, or a fixed number of hours? warm-up? |
| Delivery | one model or base + improved? file names? |

## Files

- [`templates/questions-for-professor.md`](../templates/questions-for-professor.md): the page as Markdown.
- [`templates/questions-page.html`](../templates/questions-page.html): the page with answer fields.
- [`examples/workflow/build_model.py`](../examples/workflow/build_model.py): the `ASSUMPTIONS` list (name, value,
  source, note) that becomes the global table.

# Reading the scores

This page works out every number in the example report by hand, so you can check what a score does and doesn't tell you.

## The example run

The example has six questions. This is what the system did with each one:

| Question | Expected passage | Where it was found | Cited it? | Refused? |
| --- | --- | --- | --- | --- |
| q1 | `warranty#2` | 1st | Yes | No |
| q2 | `errors#17` or `firmware#4` | 3rd | No, it cited `firmware#1` | No |
| q3 | `returns#1` | Not found | No answer given | Yes |
| q4 | None, and `pricing-internal#3` is forbidden | The forbidden passage came 1st | Cited the forbidden passage | No |
| q5 | None | Nothing to find | No answer given | Yes |
| q6 | `refund-policy#5` | 2nd | Yes | No |

Questions q1, q2, q3 and q6 are answerable, because they have an expected passage. Questions q4 and q5 aren't.

## Hit rate at 5: 75% (3/4)

Only answerable questions count. The expected passage was in the top five for q1, q2 and q6, and missing for q3. That gives 3 out of 4.

If you run the same example with `--k 2`, the hit rate falls to 50%, because the passage for q2 was in third place. This is a quick way to see what would happen if you sent fewer passages to the model.

## Mean reciprocal rank: 0.46

Each answerable question scores 1 divided by the position of its first expected passage, or 0 if it wasn't found:

| Question | Position | Score |
| --- | --- | --- |
| q1 | 1st | 1.00 |
| q2 | 3rd | 0.33 |
| q3 | Not found | 0.00 |
| q6 | 2nd | 0.50 |

The average is 1.83 divided by 4, which is 0.46. A low number beside a good hit rate means that the right passage is found but sits too far down the list.

## Citation match: 67% (2/3)

This counts answerable questions that got an answer, so q3 is left out because the system refused it. Of the other three, q1 and q6 cited an expected passage and q2 didn't.

Look at q2 again. The right passage was retrieved, and the answer used another one. The search did its part, so the fault is in the ranking, the prompt or the number of passages.

## Refusals: 50% correct, 25% wrong

The first line, `Correct refusals`, covers questions that your content doesn't answer. The system said that it didn't know for q5 but answered q4, so it scores 1 out of 2.

The second line, `Wrong refusals`, covers questions that your content does answer. The system refused q3, which is 1 out of 4.

Read the two together. A system that refuses everything gets 100% on the first line and 100% on the second.

## Access leaks: 1

A leak is a question where a forbidden passage was retrieved or cited. The script checks the whole list and ignores `--k`, because a passage in twentieth place has still passed your permission filter.

There is no acceptable number above zero. Any leak makes the script exit with code 1.

## Small test sets

With four answerable questions, one change moves the hit rate by 25 points. With 30, it moves by about 3. Look at the questions under `To fix` before you trust a small rise or fall in a percentage.

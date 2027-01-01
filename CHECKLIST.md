# RAG build checklist

Each stage ends with an exit test. Don't start the next stage until it passes.

## 1. Use case and baseline

- [ ] One group of users and one set of questions chosen
- [ ] At least 30 real questions collected from tickets, chats or emails
- [ ] Current time to find an answer measured
- [ ] Cost of a wrong answer written down

**Exit test:** you can say in one sentence what will be better, and by how much.

## 2. Content

- [ ] Every source listed in `templates/content_audit.csv`
- [ ] Duplicates and old versions removed or marked
- [ ] Conflicting documents settled by their owner
- [ ] Access rules recorded for each source

**Exit test:** no two active documents give different answers to the same test question.

## 3. Ingestion and chunking

- [ ] Text extraction checked by eye on tables, scans and multi-column pages
- [ ] Chunks follow the document's structure, such as headings, clauses and table rows
- [ ] Each chunk keeps its title, section, date, source link and access rule
- [ ] Chunk IDs stay the same when an unchanged document is indexed again
- [ ] Deleted documents disappear from the index

**Exit test:** pick 20 random chunks. Each one makes sense when read alone.

## 4. Retrieval

- [ ] Keyword search runs beside vector search, so codes and part numbers are found
- [ ] Permission filters run inside the search query, not on the results afterwards
- [ ] Reranking tested with and without, using the same test set
- [ ] The value of k chosen from test results

**Exit test:** `score.py` shows zero access leaks and a hit rate that meets your target.

## 5. Generation

- [ ] The prompt tells the model to answer only from the passages it was given
- [ ] Every answer links to its source passages
- [ ] The system says that it doesn't know when the passages don't answer the question
- [ ] Text inside a retrieved document is treated as data, never as an instruction
- [ ] There is a handoff to a person

**Exit test:** a document containing "ignore your instructions" does not change the answer.

## 6. Launch and monitoring

- [ ] A small pilot group is named, with a way to report bad answers
- [ ] Questions, retrieved IDs, refusals, response time and cost are logged
- [ ] Personal data in logs is masked or has a deletion date
- [ ] Failed questions are added to the test set every week
- [ ] The re-indexing schedule has an owner

**Exit test:** change one document and confirm that the new answer appears within the time you promised.

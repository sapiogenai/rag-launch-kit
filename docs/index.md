# RAG launch kit

The RAG launch kit tests a retrieval-augmented generation (RAG) system before real users see it. You give it a list of questions and a log of what your system did with them. A short Python script then scores the search and the answer separately, so you can see which one failed.

These pages go further than the README. They show how to connect the script to your own system, how each number is worked out, and how to fix a bad run step by step.

## Where to start

| If you want to | Read |
| --- | --- |
| Score your own system for the first time | [Getting started](getting-started.md) |
| Understand a number in the report | [Reading the scores](reading-the-scores.md) |
| See a failing run repaired | [Worked example](worked-example.md) |
| Run the check on every change, or fix an error message | [Automation and errors](automation-and-errors.md) |

## What you need

- Python 3.9 or later. There is nothing else to install.
- A RAG system that can tell you which passages it retrieved, in order.
- IDs for your passages that stay the same when an unchanged document is indexed again.

## What the kit doesn't do

It compares passage IDs. It doesn't read the answers, so it can't tell you whether a sentence is true or well written. Read a sample of answers yourself as well.

It also never connects to your system or sends data anywhere. It reads two files on your computer and prints a report.

## About the project

The kit is open source under the MIT License, and the code is [on GitHub](https://github.com/sapiogenai/rag-launch-kit). Bug reports and pull requests are welcome there.

It is made by the team at Sapiogen AI. The build stages in the kit's checklist are also described on our [RAG development services](https://sapiogenai.com/rag-development-services/) page.

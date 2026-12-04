---
title: Self-assessment
nav_title: Self-assessment
url: /contract/self-assessment/
weight: 0
series_order: 1
series_label: Self-assessment
label: Contract · Self-assessment
lede: Fifteen questions about the guarantees a data team gives its customers.
description: A self-assessment against the data engineering contract. Fifteen questions, one for each expectation, about the guarantees a data team gives the people who use its data.
---

These questions ask what you can guarantee to the people who use your data. They do not ask what your tools could provide. A guarantee holds only if it holds without an engineer remembering to add it.

Answer each question in one of three ways:

- **Yes, for every table.** It holds for every table, in every mode of load and every language, without work on each table.
- **For some tables.** It holds only for certain kinds of table, modes of load or languages, or only where an engineer has built it.
- **No.**

## The questions

| # | Can you guarantee your customers that… | Expectation |
|---|---|---|
| 1 | every row is checked before it reaches the tables they read? | Validate in staging before writing to the target |
| 2 | every table's keys are unique, and its required columns have a value? | Enforce keys and required columns |
| 3 | one bad row does not stop the rest of the day's data from loading, and is kept with the reason it was refused? | Reject rows with a duplicate key or a null, with the reason |
| 4 | a badly broken extract stops the load, and does not load the few rows that survive? | Abort when rejected rows exceed a threshold |
| 5 | a truncated or faulty extract cannot delete or overwrite a large share of a table? | Abort when changed rows exceed a threshold |
| 6 | a deployment cannot rebuild a table and lose history the source no longer holds? | Block unplanned rebuilds |
| 7 | a row is recorded as changed only when its content changed? | Compare rows, and write only those that changed |
| 8 | a row deleted at the source is removed from every table built from it, including tables loaded incrementally? | Apply deletes to the target and its dependants |
| 9 | every row records when it was inserted, last updated and deleted? | Record insert, update and delete datetimes on every row |
| 10 | where history is required, every prior version of a row can be recovered? | Keep prior versions where history is declared |
| 11 | for any number in a report, you can say which load wrote it, when, and how many rows it changed? | Log each load's outcome and row counts |
| 12 | no table loads before the tables it reads? | Run loads in dependency order |
| 13 | one failed load does not stop unrelated data from loading? | On failure, skip only dependent loads |
| 14 | a failed or late load is picked up on the next run, with no rows missed or counted twice? | Advance the bookmark only on success |
| 15 | a broken assumption about the data is recorded, with the rows that break it, before it appears as a wrong number? | Run data tests and keep failing rows |

## What the answers mean

Each answer other than *Yes, for every table* is one of two things. It is a risk your customers carry, or it is machinery your team builds and maintains by hand.

The [contract](/contract/#fifteen-expectations) describes each expectation and where it comes from. The [survey](/contract/survey/#summary) shows which tools provide each one, in full or in part.

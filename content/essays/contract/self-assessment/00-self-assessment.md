---
title: Self-assessment
nav_title: Self-assessment
url: /contract/self-assessment/
weight: 0
series_order: 1
series_label: Self-assessment
label: Contract · Self-assessment
lede: Fifteen statements about a data platform, each with a way to check it.
description: A self-assessment against the data engineering contract. Fifteen statements, one for each expectation, each with an observable check.
---

Each statement below corresponds to one of the [fifteen expectations](/contract/#fifteen-expectations). Each can be checked by observation. The check describes one way to do so, using a small batch of test data.

Record one of three results for each statement:

- **Holds for every table.** It holds for every table, in every mode of load and every language, without work specific to the table.
- **Holds for some tables.** It holds only for certain kinds of table, modes of load or languages, or only where work specific to the table has been done.
- **Does not hold.**

## The statements

| # | Statement | Check |
|---|---|---|
| 1 | Every row is checked before it is written to the target. | Load a batch with a duplicate key. The target does not hold the duplicate at any point during or after the load. |
| 2 | Every target table has unique keys and no nulls in its required columns. | Query each table for duplicate keys and for nulls in required columns. None are returned. |
| 3 | A row that breaks a key or a required column is set aside with its reason, and the other rows load. | Load a batch with one duplicate. The other rows are in the target, and the duplicate is recorded with its reason. |
| 4 | A load stops when the share of rejected rows exceeds a threshold. | Load a batch in which most rows break a key. The load stops, and the target is unchanged. |
| 5 | A load stops when the share of deleted or updated rows exceeds a threshold. | Load a batch holding a tenth of the previous rows. The load stops, and the target is unchanged. |
| 6 | A table declared not to be rebuilt cannot be dropped and recreated by a deployment. | Deploy a schema change to such a table. The deployment fails, and the rows are unchanged. |
| 7 | A row is written only when its compared columns changed. | Load the same batch twice. The second load inserts, updates and deletes nothing. |
| 8 | A row removed from the source is removed from the target and from the tables built from it, including tables loaded incrementally. | Remove a row at the source and run the pipeline. No table built from it holds the row as current. |
| 9 | Every row records when it was inserted, last updated and deleted. | Insert, update and delete a row over three loads. Each datetime falls within the load that made the change. |
| 10 | Where history is declared, every prior version of a row is kept. | Update a row twice, then delete it. All three versions can be recovered. |
| 11 | Every load records its outcome and the number of rows inserted, updated, deleted and rejected. | Run a load. The recorded counts match the changes in the target. |
| 12 | A table loads only after the tables it reads. | Run the pipeline. Each load starts after the loads it depends on have finished. |
| 13 | A failed load stops only the loads that depend on it. | Make one load fail. Its dependants are skipped, and the other loads run. |
| 14 | A bookmark advances only when its load succeeds. | Make an incremental load fail, then run it again. The second run reads the rows the first did not, and no row is loaded twice. |
| 15 | Every test and assumption records its outcome and the rows that fail it. | Add a row that breaks an assumption. The result records the failure and the row. |

## Reading the results

A statement that does not hold for every table marks an expectation that is either unmet for some tables, or met by work specific to those tables.

The [contract](/contract/#fifteen-expectations) describes each expectation and its source. The [survey](/contract/survey/#summary) records which tools provide each one, in full or in part.

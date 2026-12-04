---
title: Open-source implementation
url: /open-source/
label: Open source
lede: The data engineering contract implemented as an open-source framework.
description: The data engineering contract implemented as an open-source framework, how it differs from what dbt provides, and an invitation to implement it on other platforms.
---

## The contract implemented

[The data engineering contract](/contract/) sets out [fifteen expectations](/contract/#fifteen-expectations) of a data engineering framework, most of them described by Kimball twenty years ago. The [survey](/contract/survey/) shows that they are widely implemented, but in parts: for one kind of object, one mode of load or one language, and often left to the engineer. For an engineer to rely on them, they need to be implemented together on the major platforms.

In practice, this means an engineer can declare a table's primary key on a platform and expect the framework to provide what follows from it.

I have implemented the contract on Microsoft Fabric, as an open-source framework, [Weaver](https://weaverstack.dev/). Weaver implements all fifteen expectations, and follows the standards Kimball set out in his [subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) and his [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/). It does not care whether a table is written in Python or SQL. The contract is declared in a comment block at the top of each file, and Weaver generates the staging, comparison, rejection, logging and bookmarks from it.

Why Fabric? It is the platform I happened to be using, and I need it for work. Nothing in the contract is specific to Fabric, and it could be implemented on other platforms in the same way.

## What was once routine

Much of this was standard practice twenty years ago. A load set aside a row with a duplicate key or a missing value, kept it with the database's reason, and loaded the rest; above a limit, it stopped. Change was detected by comparing rows. A bookmark moved only when a load succeeded. Informatica PowerCenter, IBM DataStage, Oracle and Teradata provided these features, and Kimball described them as standards.

With the move to cloud platforms and SQL-first frameworks, much of this was left to the engineer, or provided only for particular kinds of object. Weaver does not introduce new practice. It provides the earlier practice by default, for every table, in every mode of load, in SQL or Python.

## Isn't this what dbt provides?

In part. dbt brought software engineering practice to analytics: version control, modular SQL, dependency management, testing and documentation. Much of the contract builds on the practices it made common.

dbt asks the engineer to describe how data is transformed and tested. The contract asks the engineer to declare what must be true of a table, and expects the framework to provide the mechanics. dbt's model contracts declare a model's columns, types and constraints, but do not provide the mechanics that make the constraints hold. As of the end of 2026, dbt leaves three areas to the engineer.

### Guarantees depend on materialisation

A table model is rebuilt on every run and does not record when its rows changed. Merging on a key requires an incremental model with a `unique_key`, which matches incoming rows to existing ones but does not make them unique. Rows removed from the source stay unless handled separately. History requires a snapshot, a separate resource with a different table shape. Macros can fill each gap. The contract asks for the primary key to be enough.

### Fault tolerance

dbt tests run after a model is built. When a uniqueness test fails, the duplicate is already in the table, and any report reading it already sees it. In an incremental model, it remains until the table is rebuilt. A failing test stops downstream models, so the data is not delivered. A test set to warn lets the duplicate through. Declared constraints do not help: on Fabric and many other platforms they are not enforced, and where they are, one violation fails the whole statement.

The contract asks for the checks to run before the target is written. The framework rejects the offending rows with the reason and loads the rest, or, where the engineer declares it, aborts and leaves the table unchanged. See [rejecting a stray row](/contract/#rejecting-a-stray-row).

### Incremental loads

dbt keeps no bookmark. An incremental model filters on a source datetime instead. A source datetime describes the data, not the point a load reached, and it becomes unreliable when a table draws on several sources. Microbatch divides the work into windows of event time, which also describes the data. The contract asks the framework to record when each table last began reading its sources on a successful load, and to start the next load from there. See [loading incrementally](/contract/#loading-incrementally).

## Meeting the data engineering contract

In Weaver, a table is an ordinary SQL file, or Python module, with a declaration in a comment block at the top. Here is a customer table loaded from a CRM's daily extract:

```sql
/*
Table ID: Sales.Customer

Description: Customer information, including the unique segment each customer belongs to.

Lineage: Daily customer load from CRM extract

Primary key: Email

Unique keys:
  - Customer id

Not null:
  - Segment

Comparison exclusions: Original source file

History: retain
*/

select [Email]
     , [Customer id]
     , [Customer name]
     , [Segment]
     , [Original source file]
  from [Staging].[CrmCustomerExtract]
```

The query returns the rows. Everything else follows from the declaration.

The keys and `Not null` decide what is rejected. A customer whose email or customer id appears twice in the extract, or who has no segment, is set aside with the reason, and the rest of the day's customers load.

The `Comparison exclusions` line decides what counts as a change. The CRM sends every customer, every day, and `Original source file` names that day's extract, so it differs for every row on every load. If it were compared, every customer would appear to change every day. Every `Row update datetime` would be today's. On a large table, the update threshold would stop every load. And `History: retain` would keep a new copy of every customer every day.

Excluded from the comparison, it is written only when the customer actually changes, so it records the extract in which the current version first appeared. That is what anyone tracing a change wants to know. One line in the declaration is the difference between a history of real changes and a daily copy of the source.

| Expectation | In Weaver | Significance |
|---|---|---|
| 1. Validate in staging before writing to the target | Every load stages its rows and runs all checks on the staged data before the target is changed. A rerun stages again. | A bad extract never leaves reports reading a half-loaded table. The engineer reruns the load rather than repairing the table. |
| 2. Enforce keys and required columns | `Primary key`, `Unique keys` and `Not null` are checked on every load. | Reports can count customers without double-counting, even on Fabric, where keys are not enforced. |
| 3. Reject rows with a duplicate key or a null, with the reason | Offending rows are set aside with the reason, and the rest load. | One malformed customer does not hold back the day's data, and the engineer has the row and the reason to send back to the CRM team. |
| 4. Abort when rejected rows exceed a threshold | `Reject percentage threshold`. | If the CRM sends a corrupt extract, the load stops and yesterday's data stays in place, rather than reports quietly losing most of their customers. |
| 5. Abort when changed rows exceed a threshold | `Delete percentage threshold` (5% by default) and `Update percentage threshold` (20%). | If the extract arrives truncated, customers are not deleted in bulk. The engineer finds out before the business does. |
| 6. Block unplanned rebuilds | `Prohibit rebuild`. | A redeployment cannot wipe years of customer history that the CRM no longer holds. |
| 7. Compare rows, and write only those that changed | Each row carries a `Row signature` over every column except the `Comparison exclusions`, and only rows whose signature changed are written. | Only real changes are recorded, so the table's change datetimes and history track what actually changed, rather than showing every row as changed on every load. When someone asks when a customer changed segment, the answer is the day it changed. |
| 8. Apply deletes to the target and its dependants | Each full load checks the primary key against the source, so deletes carry through to every table that declares one. An incremental load takes a custom delete, written in plain SQL or Python. | Each table records what was deleted and when, so a delete can be carried safely through the pipeline, including into tables loaded incrementally. |
| 9. Record insert, update and delete datetimes on every row | `Row insert datetime`, `Row update datetime` and `Row delete datetime` on every table. | Any table can answer "what changed since yesterday?" with a simple filter. The tables built from it read only the rows that changed, so their incremental loads need no proxy of their own. |
| 10. Keep prior versions where history is declared | By default, deleted and overwritten rows are discarded. `History: retain` keeps them as soft-deleted rows, each marked with its delete datetime, so every prior version remains. | Earlier segments and departed customers stay available for audit and trend reporting, in the same table, with the same authoring. |
| 11. Log each load's outcome and row counts | The load status and statistics tables record the outcome, start and end, workflow id, and rows inserted, updated, deleted and rejected. | When a figure looks wrong, the engineer can see which load wrote it, when, and how much it changed. |
| 12. Run loads in dependency order | Dependencies are read from the code, or declared under `Dependencies`. | Reports refresh only after the tables they read have loaded. |
| 13. On failure, skip only dependent loads | A failed load blocks only the loads that depend on it. | A failure in one feed does not stop unrelated reports refreshing. |
| 14. Advance the bookmark only on success | Each table's bookmark is kept in a bookmark table and advanced when the load commits. | A failed or late load is picked up on the next run, with no rows missed or counted twice. |
| 15. Run data tests and keep failing rows | Tests and assumptions are declared in their own files, and their results are recorded in a status table and the logs. | A broken assumption about the data appears as a status the team can act on, before it appears as a wrong number in a report. |

The same declaration applies to every table, in every mode of load, whether the table is written in T-SQL, Spark SQL or Python.

The authoring itself is unchanged. The table is written in the platform's own language, as a query or a Python function that returns rows. There is no template language, no macros and no generated code to read: the file runs as written, and the declaration sits in a comment the engine ignores. An engineer who has never seen Weaver can read the file, and one who stops using Weaver keeps working code.

## Invitation

I wrote Weaver for Fabric because that was the platform my clients used. I needed robust data engineering automated, so that I could focus on the business logic in plain SQL and Python and leave the standard engineering machinery to the framework. If it doesn't exist, it needs to be created.

The work does not have to be mine. The strength of a contract is that it does not depend on any framework. A primary key is declared the same way in every framework, and anyone who follows the contract gives the same guarantees. We spend less time on the tool and its edge cases, and more on the business problem.

I invite others to take the contract, implement it on their own platforms, and share an open-source implementation. If my next client uses Databricks, that is what I will do too.

---
title: Open-source implementation
url: /open-source/
label: Open source
lede: The data engineering contract implemented as an open-source framework.
description: The data engineering contract implemented on an industry platform, and how it differs from what dbt provides.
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

In part. The [survey](/contract/#how-tools-have-met-them) shows that many tools, historical and contemporary, implement these expectations in parts. dbt is one of them. It is examined here in more detail because it is the most widely used.

dbt brought software engineering practice to analytics: version control, modular SQL, dependency management, testing and documentation. It raised the standard of the field, and much of the contract builds on the practices it made common.

dbt and the contract divide responsibility differently. dbt asks the engineer to describe how data is transformed and how the result is tested. The contract asks the engineer to declare what must be true of a table, and expects the framework to provide the mechanics. dbt's model contracts can declare columns, types and constraints, but they describe a model's shape. They do not provide the mechanics that make the constraints hold.

As of the end of 2026, there are several areas where the contract asks for something dbt does not provide.

### Guarantees depend on materialisation

In dbt, what a table receives depends on how it is materialised.

A table model is rebuilt on every run, and does not record when its rows changed. Merging on a key requires an incremental model with a `unique_key`. The `unique_key` tells dbt how to match incoming rows to existing ones; it does not make them unique. Rows removed from the source are not deleted unless handled separately. History requires a snapshot, which is a separate kind of resource with a different table shape.

These gaps can be filled with macros and custom strategies. That is different from declaring a primary key and having the framework provide what follows from it.

### Fault tolerance

dbt tests run after a model is built. When a uniqueness test fails, the duplicate rows are already in the table. dbt can stop downstream models and store the failing rows for inspection, but anything that reads the table directly, such as a report, already sees the duplicate.

In an incremental model, a duplicate remains after later loads, because they insert and update but do not remove it. It stays until the table is rebuilt.

When a load contains a violation, the engineer needs one of two outcomes: reject the offending rows and load the rest, or abort the load and leave the table as it was. dbt tests provide neither, because the violation is already written. A failing test stops downstream models, and the data is not delivered. A test set to warn lets the duplicate through.

Declared constraints do not resolve this. On many analytical platforms, including Fabric, primary and unique keys can be declared but are not enforced. Where a constraint is enforced, a violation fails the whole statement. That is an abort, with no option to reject only the offending row.

As the survey shows, Oracle, Teradata, Informatica PowerCenter and IBM DataStage set aside the rows the database refused for a duplicate key or a null, kept them with the reason, and loaded the rest. Among the contemporary tools, this is uncommon.

The contract asks for the checks to run before the target is written: reject the rows that break the declaration, keep them with the reason, and load the rest, or, where the engineer declares it, abort and leave the table unchanged. As described in [rejecting a stray row](/contract/#rejecting-a-stray-row), both should be provided by the framework, with rejection as the default.

### Incremental loads

dbt does not expose pipeline state as data, and in particular keeps no bookmark. As the [contract](/contract/#loading-incrementally) describes, an incremental load needs one. Without it, other columns, such as source datetimes, are used instead. A source datetime describes the source data, not the point a load reached, and it becomes unreliable when a table draws from several sources through joins.

A row update datetime added to the target does not solve this either. If it is included when rows are compared, every row appears changed. Even when handled correctly, it cannot represent a load that only deleted rows, changed nothing, or loaded partially. These cases occur in most pipelines over time.

dbt's microbatch strategy divides the work into windows of event time, with a lookback for late data, and can retry failed batches. Its documentation refers to a bookmark, but it determines which window of event time to process next, not where the pipeline last successfully began reading its sources. Event time describes the data; a bookmark describes the pipeline.

Without a bookmark, an engineer either accepts a less reliable incremental load or builds the mechanism separately. The mechanism itself is simple: record when each table last began reading its sources on a successful load, and start the next load from there.

## Meeting the data engineering contract

In Weaver, a table is an ordinary SQL file, or Python module, with a declaration in a comment block at the top. Here is a customer table loaded from a CRM's daily extract:

```sql
/*
Table ID: Sales.Customer

Description: One row per customer, from the CRM's daily extract.

Lineage: Daily customer extract from the CRM

Primary key: Customer id

Comparison columns: Customer name, Email, Segment

History: retain
*/

select [Customer id]
     , [Customer name]
     , [Email]
     , [Segment]
     , [Source file]
  from [Staging].[CrmCustomerExtract]
```

The query returns the rows. Everything else follows from the declaration.

Take the `Comparison columns` line. The CRM sends every customer, every day, and `Source file` names that day's extract, so it differs for every row on every load. Without the line, every customer would appear to change every day. Every `Row update datetime` would be today's. On a large table, the update threshold would stop every load. And `History: retain` would keep a new copy of every customer every day.

With it, a row is written only when the customer's name, email or segment has actually changed. `Source file` then records the extract in which the current version first appeared, which is what anyone tracing a change wants to know. One line in the declaration is the difference between a history of real changes and a daily copy of the source.

| Expectation | In Weaver | Significance |
|---|---|---|
| 1. Validate in staging before writing to the target | Every load stages its rows and runs all checks on the staged data before the target is changed. A rerun stages again. | A load that fails its checks leaves the target as it was. |
| 2. Enforce keys and required columns | `Primary key`, `Unique keys` and `Not null` are checked on every load. | Keys hold on platforms that do not enforce them, including Fabric. |
| 3. Reject rows with a duplicate key or a null, with the reason | Offending rows are set aside with the reason, and the rest load. | One stray row neither stops the load nor reaches the table. |
| 4. Abort when rejected rows exceed a threshold | `Reject percentage threshold`. | A broken source stops the load, rather than loading mostly rejects. |
| 5. Abort when changed rows exceed a threshold | `Delete percentage threshold` (5% by default) and `Update percentage threshold` (20%). | A truncated extract or a faulty join cannot empty or rewrite an established table. |
| 6. Block unplanned rebuilds | `Prohibit rebuild`. | A deployment cannot drop history that the sources no longer hold. |
| 7. Compare rows, and write only those that changed | Each row carries a `Row signature` over its `Comparison columns`, or every non-key column by default, and only rows whose signature changed are written. | An update datetime records a real change, not a new extract. |
| 8. Apply deletes to the target and its dependants | Each full load checks the primary key against the source, so deletes carry through to every table that declares one. An incremental load takes a custom delete, written in plain SQL or Python. | Deletes need no separate process. |
| 9. Record insert, update and delete datetimes on every row | `Row insert datetime`, `Row update datetime` and `Row delete datetime` on every table. | Every table can say what changed and when, without a snapshot. |
| 10. Keep prior versions where history is declared | By default, deleted and overwritten rows are discarded. `History: retain` keeps them as soft-deleted rows, each marked with its delete datetime, so every prior version remains. | Soft deletes apply while the authoring and the table's schema stay as they are. |
| 11. Log each load's outcome and row counts | The load status and statistics tables record the outcome, start and end, workflow id, and rows inserted, updated, deleted and rejected. | Every row can be traced to the load that wrote it. |
| 12. Run loads in dependency order | Dependencies are read from the code, or declared under `Dependencies`. | |
| 13. On failure, skip only dependent loads | A failed load blocks only the loads that depend on it. | |
| 14. Advance the bookmark only on success | Each table's bookmark is kept in a bookmark table and advanced when the load commits. | An incremental load resumes from where the last successful load began, not from a proxy. |
| 15. Run data tests and keep failing rows | Tests and assumptions are declared in their own files, and their results are recorded in a status table and the logs. | A failure is visible, and its cause can be traced. |

The same declaration applies to every table, in every mode of load, whether the table is written in T-SQL, Spark SQL or Python.

The authoring itself is unchanged. The table is written in the platform's own language, as a query or a Python function that returns rows. There is no template language, no macros and no generated code to read: the file runs as written, and the declaration sits in a comment the engine ignores. An engineer who has never seen Weaver can read the file, and one who stops using Weaver keeps working code.

## Purpose

dbt has had a large and lasting effect on data engineering, and this comparison is not intended to diminish it. It is a statement of where current tools, dbt among them, leave gaps against the contract.

I would be glad to see dbt close these gaps across the major platforms and languages. It would mean I don't have to do the work.

People have asked whether I should be creating another framework when dbt is so widely used. I had to: I needed an end-to-end pipeline I could rely on, without layers of macros on top of an existing framework.

Weaver is offered as one implementation of the contract. Others, on other platforms, would be welcome.

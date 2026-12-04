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

I have implemented the contract on Microsoft Fabric, as an open-source framework, [Weaver](https://weaverstack.dev/). Weaver demonstrates the data engineering contract in practice. It follows the standards Kimball set out in his [subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) and his [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/). It does not care whether a table is written in Python or SQL. The contract is declared in a comment block at the top of each file, and Weaver provides the staging, comparison, rejection, logging and bookmarks that follow from it.

Why Fabric? It is the platform I happened to be using, and I need it for work. Nothing in the contract is specific to Fabric, and it could be implemented on other platforms in the same way.

## What was once routine

Much of this was standard practice twenty years ago. A load set aside a row with a duplicate key or a missing value, kept it with the database's reason, and loaded the rest; above a limit, it stopped. Change was detected by comparing rows. A bookmark moved only when a load succeeded. Informatica PowerCenter, IBM DataStage, Oracle and Teradata provided these features, and Kimball described them as standards.

With the move to cloud platforms and SQL-first frameworks, much of this was left to the engineer, or provided only for particular kinds of object. Weaver does not introduce new practice. It provides the earlier practice by default, for every table, in every mode of load, in SQL or Python.

## Isn't this what dbt provides?

In part. dbt does a great deal. It brought version control, modular SQL, dependency management, testing and documentation to analytics, and much of the contract builds on the practices it made common. As of the end of 2026, it leaves these to the engineer, to an extent that depends on the platform:

- **Keys are not enforced consistently.** dbt passes declared constraints to the platform, and whether a primary or unique key is enforced depends on the platform. A `unique_key` matches incoming rows to existing ones but does not make them unique.
- **Tests run after the write.** When a uniqueness test fails, the duplicate is already in the table that reports read.
- **Rows are not rejected.** A load cannot set aside the offending rows with a reason and load the rest. It fails, or it lets them through.
- **Changes are not limited.** Nothing stops a truncated extract from deleting or overwriting rows in bulk.
- **Deletes are not carried through by default.** Depending on the platform and the incremental strategy, rows removed from the source remain in an incremental model unless handled separately.
- **Change datetimes and history depend on materialisation.** A table model is rebuilt on every run, and history requires a snapshot, a separate resource with a different table shape.
- **No bookmark is recorded.** An incremental model filters on a source datetime, which describes the data, not the point a load reached.

Without these, teams meet the same problems. Duplicates in an incremental model persist until a full refresh. On platforms that merge, a load fails because the source holds the same key twice. Late-arriving rows fall outside the lookback window and are missed. Deleted records linger in reports. A full refresh is run to repair the table, at the cost of time and compute, and the business often finds the wrong number before the engineer does.

Some of these compound: errors can get into the table, but there is no record of a safe point to resume from.

Macros, custom materialisations and packages, written in Jinja around the SQL, can fill many of these gaps. Each fills them for the models that use it, so the same engineering standards are not applied uniformly across tables.

dbt's [microbatch](https://docs.getdbt.com/docs/build/incremental-microbatch) chooses its batches from the current time and a set `lookback`, counted in event time, a datetime in the data: "dbt will process batches according to the current timestamp and the configured `lookback`." It does not record whether the models it reads have loaded cleanly up to that window.

I would like to see a simpler dbt model, where I can focus solely on the business logic and rely on the framework for the rest. One thing I would like is the resume point, a [bookmark](/contract/pipelines/#the-bookmark), offered as data the model can select:

```sql
select *
  from {{ ref('orders') }}
 where row_updated_at > {{ bookmark() }}

-- bookmark():     when this model's last clean load began
-- row_updated_at: when the row last changed in orders
```

This would allow each load to pick up every row that changed since its last clean load began, however late it arrived. Much business data keeps changing for months or years after the date it records, such as an order refunded or a claim reopened, and each change would be picked up when it happens.

Alongside it, `{{ bookmark(ref('orders')) }}` would say how far `orders` has loaded cleanly. Each load would then know where to start, and whether its ancestors are safe to start from. Incremental loads could then resume without loss.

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

The keys and `Not null` decide what is rejected. A customer whose email or customer id appears twice in the extract, or who has no segment, is set aside with the reason, and the rest of the day's customers load. The rows set aside are kept in `Sales.Customer_Reject`, in the same schema, with the table's columns and the reason, until the next load replaces them. The engineer reads them as they would read the table.

The `Comparison exclusions` line decides what counts as a change. The CRM sends every customer, every day, and `Original source file` names that day's extract, so it differs for every row on every load. If it were compared, every customer would appear to change every day. Every `Row update datetime` would be today's. On a large table, the update threshold would stop every load. And `History: retain` would keep a new copy of every customer every day.

Excluded from the comparison, it is written only when the customer actually changes, so it records the extract in which the current version first appeared. That is what anyone tracing a change wants to know. One line in the declaration is the difference between a history of real changes and a daily copy of the source.

Some of what follows is not in the declaration at all, because the defaults apply. On a large customer table, if the CRM sends only half its customers one morning, a full load would delete the other half. That is more than the default delete threshold of 5%, so the load stops before the table is written, and yesterday's customers stay in place. The engineer finds out from the load log, before anyone reads a report. By default the thresholds apply to tables of a million rows or more, and `Stability row threshold` sets that size for each table.

A table written in Python follows the same contract. Here is the order table, loaded incrementally from the CRM's daily order files:

```python
"""
Table ID: Sales.Order

Description: Confirmed customer orders, with their amount and status.

Lineage: Daily order files from CRM

Primary key: Order id

Not null:
  - Customer id

Incremental: true

Schema:
  Order id: string
  Customer id: string
  Order date: date
  Amount: decimal(18,2)
  Order status: string
"""

from Files.Crm__OrderExtract import Crm__OrderExtract
from weaver import Table


class Sales__Order(Table):
    def read(self):
        extract = Crm__OrderExtract(self)
        arrived = extract.files_since(self.bookmark())
        if not arrived:
            return self.empty_dataframe(), None

        root = extract.spark_path()
        rows = (
            self.spark.read.option("header", True)
            .csv([f"{root}/{path.name}" for path in sorted(arrived)])
            .selectExpr(
                "`Order id`",
                "`Customer id`",
                "cast(`Order date` as date) as `Order date`",
                "cast(`Amount` as decimal(18,2)) as `Amount`",
                "`Order status`",
            )
        )
        cancelled = rows.where("`Order status` = 'cancelled'").select("`Order id`")
        return rows.where("`Order status` <> 'cancelled'"), cancelled
```

The function reads only the files that arrived since the table's bookmark, and returns two things: the orders, and the ids of the orders cancelled in those files.

Everything else is the same as for the customer table. Weaver stages the orders, rejects any with a duplicate order id or no customer id, compares the rest with the table, applies the cancellations as deletes, records the change datetimes, and moves the bookmark only if the load succeeds. If tonight's load fails, tomorrow's load reads both nights' files.

| Expectation | In Weaver | Significance |
|---|---|---|
| 1. Validate before writing to the target | Every load stages its rows and runs all checks on the staged data before the target is changed. A rerun stages again. | A bad extract never leaves reports reading a half-loaded table. The engineer reruns the load rather than repairing the table. |
| 2. Enforce keys and required columns | `Primary key`, `Unique keys` and `Not null` are checked on every load. | Reports can count customers without double-counting, even on Fabric, where keys are not enforced. |
| 3. Reject rows with a duplicate key or a null, with the reason | Offending rows are set aside with the reason, and the rest load. | One malformed customer does not hold back the day's data, and the engineer has the row and the reason to send back to the CRM team. |
| 4. Abort when rejected rows exceed a threshold | `Reject percentage threshold`. | If the CRM sends a corrupt extract, the load stops and yesterday's data stays in place, rather than reports quietly losing most of their customers. |
| 5. Abort when changed rows exceed a threshold | `Delete percentage threshold` (5% by default) and `Update percentage threshold` (20%), on tables of at least `Stability row threshold` rows (a million by default). | If the extract arrives truncated, customers are not deleted in bulk. The engineer finds out before the business does. |
| 6. Block unplanned rebuilds | `Prohibit rebuild`. | A redeployment cannot wipe years of customer history that the CRM no longer holds. |
| 7. Write only the rows that changed | Each row carries a `Row signature` over every column except the `Comparison exclusions`, and only rows whose signature changed are written. | Only real changes are recorded, so the table's change datetimes and history track what actually changed, rather than showing every row as changed on every load. When someone asks when a customer changed segment, the answer is the day it changed. |
| 8. Apply deletes to the target and its dependants | Each full load checks the primary key against the source, so deletes carry through to every table that declares one. An incremental load takes a custom delete, written in plain SQL or Python. | Each table records what was deleted and when, so a delete can be carried safely through the pipeline, including into tables loaded incrementally. |
| 9. Record insert, update and delete datetimes on every row | `Row insert datetime`, `Row update datetime` and `Row delete datetime` on every table. | Any table can answer "what changed since yesterday?" with a simple filter. The tables built from it read only the rows that changed, so their incremental loads need no proxy of their own. |
| 10. Keep prior versions where history is declared | By default, deleted and overwritten rows are discarded. `History: retain` keeps them as soft-deleted rows, each marked with its delete datetime, so every prior version remains. | Earlier segments and departed customers stay available for audit and trend reporting, in the same table, with the same authoring. |
| 11. Log each load's outcome and row counts | The load status and statistics tables record the outcome, start and end, workflow id, and rows inserted, updated, deleted and rejected. | When a figure looks wrong, the engineer can see which load wrote it, when, and how much it changed. |
| 12. Run loads in dependency order | Dependencies are read from the code, or declared under `Dependencies`. | Reports refresh only after the tables they read have loaded. |
| 13. On failure, skip only dependent loads | A failed load blocks only the loads that depend on it. | A failure in one feed does not stop unrelated reports refreshing. |
| 14. Read changes from the last successful load | Each table's bookmark is kept in a bookmark table and advanced when the load commits. | A failed or late load is picked up on the next run, with no rows missed or counted twice. |
| 15. Run data tests and keep failing rows | Tests and assumptions are declared in their own files, and their results are recorded in a status table and the logs. | A broken assumption about the data appears as a status the team can act on, before it appears as a wrong number in a report. |

The same declaration applies to every table, in every mode of load, whether the table is written in T-SQL, Spark SQL or Python.

The authoring itself is unchanged. The table is written in the platform's own language, as a query or a Python function that returns rows. There is no template language, no macros and no generated code to read: the file runs as written, and the declaration sits in a comment the engine ignores. An engineer who has never seen Weaver can read the file, and one who stops using Weaver keeps working code.

Weaver's reference follows the contract's sheets: [Table documents](https://docs.weaverstack.dev/reference/weaver-documents/table/) for [Tables](/contract/tables/), [Folder documents](https://docs.weaverstack.dev/reference/weaver-documents/folder/) for [Files](/contract/files/), [Incremental loading](https://docs.weaverstack.dev/reference/incremental-loading/) and [Load behaviour](https://docs.weaverstack.dev/reference/operation-behaviour/load/) for [Pipelines](/contract/pipelines/), and [Test documents](https://docs.weaverstack.dev/reference/weaver-documents/test/) and [Assumption documents](https://docs.weaverstack.dev/reference/weaver-documents/assumption/) for [Tests and assumptions](/contract/tests/).

## Invitation

I wrote Weaver for Fabric because that was the platform my clients used. I needed robust data engineering automated, so that I could focus on the business logic in plain SQL and Python and leave the standard engineering machinery to the framework. If it doesn't exist, it needs to be created.

The work does not have to be mine. The strength of a contract is that it does not depend on any framework. A primary key is declared the same way in every framework, and anyone who follows the contract gives the same guarantees. It also lets each implementation use the best of its platform. Change datetimes can come from SQL Server's temporal tables or Snowflake's row timestamps, and the framework builds them where a platform has no such feature. We spend less time on the tool and its edge cases, and more on the business problem.

I invite others to take the contract, implement it on their own platforms, and share an open-source implementation. If my next client uses Databricks, that is what I will do too.

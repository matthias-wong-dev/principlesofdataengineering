---
title: The data engineering contract
nav_title: The data engineering contract
url: /contract/
weight: 0
label: Contract · Open specification
lede: What a framework must satisfy to be a data engineering framework, whatever the language or engine.
description: What a framework must satisfy to be a data engineering framework, whatever the language or engine. An opening essay and four sheets, for tables, files, pipelines, and tests and assumptions.
---

## We lack a contract

Our field lacks a contract.

A data engineering contract is an agreement on the mechanics of a data engineering pipeline that no one should have to reinvent: staging, merging, rejecting bad rows, keeping history, recording changes, ordering dependencies, resuming after a failure. Like the standards of electrical engineering, these are safety practices, learned the hard way, and they should be expected on any platform.

Platform vendors should provide them, or frameworks can supply them for a platform. What a data engineer should never have to do is reinvent the machinery of record-keeping just to load a spreadsheet.

## Kimball's standards

Ralph Kimball and his colleagues described most of it more than twenty years ago. *The Data Warehouse ETL Toolkit* (Kimball and Caserta, 2004) set out the subsystems every warehouse needs, revised in 2007 as [34 subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/). Among them are change data capture, data cleansing, error event tracking, an audit dimension, a slowly changing dimension manager, a surrogate key generator, a job scheduler, recovery and restart, and lineage and dependency.

In 2007, Kimball's [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/) described quality screens: tests run inside the load on columns, on structures such as primary keys, and on business rules. Each failure is recorded as a row in an [error event schema](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/error-event-schema/), with the screen, the record and the reason. Each screen has an action: halt the process, send the record to a suspense file, or tag it and let it through. Some screens compare a load with history, such as a total that should not move by more than 10% from one month to the next.

Kimball's own preferences differ from this contract in places: he favoured tagging a bad record and letting it through over setting it aside. But anyone who knows this work will recognise most of what follows. What Kimball described is a set of standards for each team to build to. It is not a set of guarantees a framework owes.

## Fifteen expectations

Drawn together, Kimball's subsystems and the practice since amount to fifteen expectations of any data engineering framework.

1. **Validate in staging before writing to the target.** Every check runs on the staged data before the target is touched. If the apply then fails partway, running it again from staging completes it. *(Recovery and restart.)*
2. **Enforce keys and required columns.** The declared primary and unique keys, and the columns that must not be null, hold for every row written. *(Quality screens on columns and structures.)*
3. **Reject rows with a duplicate key or a null, with the reason.** The rejected rows are kept with the reason, and the remaining rows load. *(Error event tracking.)*
4. **Abort when rejected rows exceed a threshold.** The threshold is a count or a percentage of the batch. Above it, the load stops before the target is written. *(A screen's action to halt.)*
5. **Abort when changed rows exceed a threshold.** A load that would delete or update more than a set share of the table stops before the target is written. *(Screens against history.)*
6. **Block unplanned rebuilds.** A rebuild that would drop a table's data, and with it any history the sources no longer hold, runs only when explicitly allowed.
7. **Compare rows, and write only those that changed.** Incoming rows are compared with the target, and unchanged rows are not rewritten. *(Change data capture, by comparing with the prior copy.)*
8. **Apply deletes to the target and its dependants.** A row deleted at source is deleted, or marked deleted, in the target and in the tables built from it. *(Change data capture.)*
9. **Record insert, update and delete datetimes on every row.** Every table carries, for each row, when it was inserted, last updated and deleted. *(The audit dimension.)*
10. **Keep prior versions where history is declared.** A table declared to keep history keeps each prior version of a row. *(The slowly changing dimension manager.)*
11. **Log each load's outcome and row counts.** The log records the outcome, start and end, and the rows inserted, updated, deleted and rejected. *(The audit dimension and workflow monitor.)*
12. **Run loads in dependency order.** A table loads after the tables it reads from. *(The job scheduler; lineage and dependency.)*
13. **On failure, skip only dependent loads.** Loads that do not depend on the failed one still run. *(The job scheduler; problem escalation.)*
14. **Advance the bookmark only on success.** The point from which the next incremental load reads moves only when the load commits. *(Change data capture: "all changed data must be identified".)*
15. **Run data tests and keep failing rows.** Tests run on the data, and the rows that fail are kept for inspection. *(Quality screens, each "simply a test".)*

Blocking unplanned rebuilds is the one expectation without a source in Kimball. A safe rerun is not listed separately: it follows from validating before the write, writing by key, and advancing the bookmark only on success.

## How tools have met them

Over the same decades, platforms and tools built many of these expectations in. I surveyed fourteen of them to see which provide each one. The historical group is Teradata, Oracle (with Oracle Data Integrator), SQL Server with SSIS, Informatica PowerCenter and IBM DataStage. The contemporary group is dbt, SQLMesh, Dataform, Snowflake, Databricks Lakeflow, Power Query, Azure and Fabric Data Factory, and the ingestion services Fivetran and Estuary. Orchestrators such as Airflow, Dagster and Prefect are not included: they run the code that loads data, and leave these expectations to it.

A tool counts for an expectation if it provides it, in full or in part. Many features exist only in one kind of object, or one mode of load; where that is so, the tables say so. If a tool provides something that is missing here, let me know and I can update the survey.

**Loading**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 1. Validate in staging before writing to the target | Oracle Data Integrator checks keys, nulls and an error limit in its staging table before the apply. Teradata MultiLoad acquires into work tables first, and a failed apply is restarted to completion. | SQLMesh runs blocking audits before it promotes a plan; dbt checks a model's contract before building it; Lakeflow applies its expectations as it writes. |
| 2. Enforce keys and required columns | Built into the engines: types, `NOT NULL`, primary and unique keys. | Types and `NOT NULL` are enforced; primary and unique keys mostly are not, on Snowflake and Databricks. dbt's contracts enforce what the platform supports, for SQL models. |
| 3. Reject rows with a duplicate key or a null, with the reason | Standard for rows the database refused: Oracle `LOG ERRORS` (every null; duplicates on conventional inserts), Teradata error tables (primary-index duplicates and nulls), PowerCenter reject files, DataStage reject links, SSIS error outputs (row by row, without fast load). Each keeps the database's reason. Some paths still fail the whole statement. | Rare. Snowflake keeps rows with nulls in an error table and loads the rest; Azure Data Factory does the same for duplicate keys and nulls on SQL destinations. Elsewhere a duplicate is loaded, because keys are not enforced, or merged into the existing row by an incremental model; an engineer who wants it set aside has to build that by hand. A null is usually caught by a test after the table is written, or fails the whole load. |
| 4. Abort when rejected rows exceed a threshold | Oracle `REJECT LIMIT` and Teradata `LOGGING ERRORS WITH LIMIT` count these rows and roll back above the limit. DataStage aborts after a count or a percentage; PowerCenter stops after a number of errors. Teradata's utility limits exclude duplicates, and SSIS has no limit for them. | Zero tolerance only: an enforced `not_null` in a dbt contract, Lakeflow's `expect_or_fail` and Estuary's schema fail on the first violation. Snowflake's limit is per file. dbt tests take thresholds, but run after the table is published. |
| 5. Abort when changed rows exceed a threshold | Kimball's screens against history. No tool found. | No tool found. |
| 6. Block unplanned rebuilds | PowerCenter truncates a target only where the option is set on it. | Opt-in per table: dbt `full_refresh: false`, Dataform `protected`, SQLMesh `disable_restatement`, Lakeflow `pipelines.reset.allowed`, Estuary `retain_existing_data_on_backfill`. A Fivetran re-sync keeps existing rows in its soft-delete and history modes. |

**Change and history**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 7. Compare rows, and write only those that changed | DataStage Change Capture, PowerCenter dynamic lookups, Oracle Data Integrator incremental update, the SSIS slowly changing dimension transform. Each in the jobs that use it. | Only in history objects: dbt snapshots, SQLMesh type 2 models, Lakeflow change capture from snapshots. Ordinary incremental loads rewrite every matched row. Fivetran and Estuary take changes from the source rather than comparing. |
| 8. Apply deletes to the target and its dependants | Oracle Data Integrator journals; SQL Server change data capture. By hand elsewhere. | Snowflake streams and dynamic tables; Lakeflow change capture; Estuary from change data capture; Fivetran as soft deletes, where the connector captures them. dbt snapshots and SQLMesh type 2 models by configuration. Full rebuilds, by rebuilding. |
| 9. Record insert, update and delete datetimes on every row | Kept with history: Teradata transaction-time tables, SQL Server temporal tables, the effective dates of slowly changing dimension stages. | Kept with history: dbt snapshots, SQLMesh type 2 models, Lakeflow change capture. Fivetran stamps every row with its sync datetime; Estuary with its last-modified datetime. |
| 10. Keep prior versions where history is declared | Kept by the engine: Teradata temporal tables, Oracle Flashback Data Archive, SQL Server temporal tables. Type 2 wizards and stages in the ETL tools. | dbt snapshots, SQLMesh type 2 models, Lakeflow change capture, Fivetran history mode, Estuary history mode. |

**Running**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 11. Log each load's outcome and row counts | PowerCenter and DataStage keep row counts per run; SSIS logs execution. | Lakeflow event log, Snowflake query history, dbt run results, Fivetran sync logs, Estuary statistics. |
| 12. Run loads in dependency order | Declared by hand: precedence constraints, workflow links, load plans. | Inferred from the code in dbt, SQLMesh, Dataform and Lakeflow. |
| 13. On failure, skip only dependent loads | By configuration: SSIS precedence constraints, workflow link conditions. | Mostly standard: a failure skips its descendants and the rest continue. |
| 14. Advance the bookmark only on success | PowerCenter saves mapping variables only when a session succeeds; Oracle Data Integrator journals; SQL Server change tracking. | Snowflake streams advance only on commit; SQLMesh records processed intervals; Fivetran and Estuary keep their own cursors and checkpoints; dbt microbatch by configuration. |
| 15. Run data tests and keep failing rows | Add-ons: DataStage data rules, PowerCenter data validation. | Built in: dbt tests, SQLMesh audits, Dataform assertions, Lakeflow expectations. Most run after the table is written. |

The survey was made in December 2026, from each vendor's documentation. The [full survey](/contract/survey/) lists the tools that provide each expectation, with a page for each tool and a source for every finding.

## We need a contract

The survey shows these expectations are widely understood and widely wanted. Nearly every one has been built somewhere, much of it twenty years ago. All but one are provided by at least half the tools surveyed, and most by more. The exception, aborting when changed rows exceed a threshold, Kimball set out and no tool surveyed provides. But each is provided separately, often for one kind of object or one mode of load, and some that were routine in the historical tools, such as setting aside a row with a duplicate key, are now largely gone, and an engineer who wants them has to build them by hand. They are seldom found together, holding for a table across its whole cycle: its first load, every incremental load, a rebuild and a rerun.

Being met in parts is harder to work with than it sounds, because each part comes attached to a choice. In dbt, a table that compares its rows before writing them must be a snapshot, which also takes on history and a different shape; an ordinary incremental model rewrites every matched row, and a rebuild compares nothing. SQLMesh compares rows only in its type 2 models, and Lakeflow only in change capture from snapshots. The same holds for history: dbt keeps the datetime a row changed in a snapshot, but an ordinary table has no such column unless the engineer adds one. To get one guarantee, the engineer chooses a kind of object, and with it accepts whatever else that object does, or leaves out. Change the choice later, and the guarantees change with it.

The guarantees that do exist are mostly built for SQL. dbt's model contracts, for example, do not apply to its [Python models](https://docs.getdbt.com/reference/resource-configs/contract). Lakeflow is the main exception. Yet Python is now an ordinary language for data engineering, used wherever SQL cannot reach.

Where the expectations are not met, the cost is familiar. Pipelines are fragile: a duplicate slips in, a delete never arrives, a failed load leaves half a table. Each team builds its own staging, comparison and logging, and builds them again on the next platform. And a newcomer has no way to know what is expected, because nothing written down says so.

Data contracts, a growing practice, agree schemas and expectations between the producers and consumers of data, and dbt's model contracts do something similar for a single model. Both describe the data, rather than what a framework must do with it. What has never existed is the declaration: an engineer states a table's keys once, and the expectations then hold for that table in every mode, on any platform.

These expectations are old enough, and common enough, to be written down as a contract.

## What does a contract look like?

A contract divides the work between the engineer and the framework.

The engineer **declares** the table: what it represents, its keys, any surrogate identity, the columns that must have a value, whether it loads incrementally, and whether it keeps history. The engineer does not describe the plumbing.

The framework **guarantees** what follows from the declaration. Given a primary key, it stages, compares, rejects, applies, keeps history, records change datetimes, orders the load and keeps a resume point. The engineer writes the logic that produces the rows.

> Declare the keys, and the plumbing should come for free, in any language.

The engineer should be able to swap the engine, from T-SQL to Python, and the same contract should still hold, with the same engineering outcome.

The contract does not say how a guarantee is met. It is independent of engine and language, and a framework should meet it in whatever way works best on its platform, so that engineers get the best outcome on each. What a framework should not do is ask the engineer to reinvent the basics.

## What a contract solves

A contract solves many common problems, and allows engineers to work together. Here are some examples.

### Controlling change

A batch load that controls its changes follows a known pattern. Stage the incoming data. Compare it with the target on the keys, to find what is new and what has changed. Anti-join to find what has gone. Merge the changes, apply the deletes, and along the way record when each row was inserted, updated and deleted.

These have been the basics of data engineering since the first data warehouses. We know that pipelines work up to a point without them, and then start paying the price, usually sooner rather than later.

With a contract, a data engineer can join any team and expect them to be there. Or, where they are not built in, know exactly which problems they are going to run into.

### Rejecting a stray row

Every pipeline eventually meets a row that duplicates a primary key. In almost every case, stopping ten thousand rows because of one violation is a bad idea: the business does not get its data because of one stray row. Most often, the right thing to do is to reject the violation, keep it for attention, and let the rest continue.

That is not right in every case. A table that must balance, such as a ledger, should never be published with a row missing, and its engineer declares that a violation aborts the load instead. But rejection is right in many cases, and a data engineer should not need to hand-roll it for every engine they touch.

### Loading incrementally

A proper incremental load needs two things. The first is a resume point: when the table last loaded successfully. The second is a record of how its sources have changed, so that the resume point can be compared with upstream data to pick up the changed rows.

This is basic. Without it, engineers fall back on proxies, such as the latest update datetime already in the target. That works for the easy cases. But things go wrong, and when they do, the proxies are a nightmare to untangle.

Every engineer needs this built in, not derived again from first principles. With a contract, when a situation calls for an incremental load, the framework supplies the components, and the pattern is ready to apply.

### Defining tests and assumptions

Automated testing is an essential part of any serious engineering framework, and many data engineering frameworks already provide parts of it. Given its importance, we should be clear about what we expect of it.

Checks in data engineering answer two fundamentally different questions, and they are often mixed together:

- Did we build it right? That is a test.
- Is the world still what we built it for? That is an assumption.

A failing test means our logic is wrong, and the engineer fixes the code. A failing assumption means the data has changed under the logic, and someone has to look at the data, often with the business. The code may be fine.

A test compares an expected result with an actual one, each calculated independently, and passes when they agree. An assumption returns the rows that contradict something we believe about the data, and passes when it returns no rows. Either could be written as the other, but that would hide who needs to act.

Tests and assumptions are common tools for engineers to target the sources of failure. Engineers should not be hand-writing their own symmetric differences to compare expected and actual results, or building separate logging for every check. Tests and assumptions should be defined in the contract, so that the machinery for running them, comparing their results, recording them and acting on them can be expected.

## An open specification

This proposes an open specification for data engineering. It is simply a statement, in plain language, of what a data engineer declares, such as primary keys, unique keys, identity, columns that must not be null, dependencies and history, and of what a data engineer should expect a framework to provide in return. It also shows where a framework falls short.

It is set out in four sheets: [Tables](/contract/tables/), [Files](/contract/files/), [Pipelines](/contract/pipelines/), and [Tests and assumptions](/contract/tests/). In them, *must* is a requirement, and *should* is a strong default that a framework may depart from only for a stated reason.

My hope is that the specification gives data engineers a shared standard across the major platforms, so that frameworks can begin to meet it at industry scale. And even if it is not adopted, it at least makes clear what we should be expecting.

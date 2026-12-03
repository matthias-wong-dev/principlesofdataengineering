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

## Fourteen expectations

Drawn together, Kimball's subsystems and the practice since amount to fourteen expectations of any data engineering framework.

1. **Stage, then apply in one step**, so that a failed load leaves its target as it was. *(Recovery and restart.)*
2. **Enforce the declared shape**: the keys, and the columns that must have a value. *(Quality screens on columns and structures.)*
3. **Reject a row that breaks a key** — a duplicate, or a missing value — and keep it with the reason, while the rest loads. *(Error event tracking.)*
4. **Abort above a limit**, leaving the target unchanged. *(A screen's action to halt.)*
5. **Guard against abnormal change**: a load that deletes or updates an unusual share of a table, or a rebuild that would drop its data. *(Screens against history.)*
6. **Write only rows that changed**, found by comparison. *(Change data capture, by comparing with the prior copy.)*
7. **Carry deletes through** to the tables that depend on them. *(Change data capture.)*
8. **Keep change datetimes and history.** *(The slowly changing dimension manager and surrogate key generator.)*
9. **Record each load**, with its outcome and the rows it inserted, updated, deleted and rejected. *(The audit dimension and workflow monitor.)*
10. **Make a rerun safe**, and a reload a controlled operation. *(Recovery and restart.)*
11. **Order the work by its dependencies.** *(The job scheduler; lineage and dependency.)*
12. **Contain a failure** to what depends on it. *(The job scheduler; problem escalation.)*
13. **Keep the resume point** for each incremental load. *(Change data capture: "all changed data must be identified".)*
14. **Test the data**, and keep what fails. *(Quality screens, each "simply a test".)*

The rebuild guard in the fifth is the one this contract adds outright; the rest have a source in Kimball.

## How tools have met them

Over the same decades, platforms and tools built many of these expectations in. To see how far, I surveyed seventeen of them against this contract. The historical group is Teradata, Oracle (with Oracle Data Integrator), SQL Server with SSIS, Informatica PowerCenter and IBM DataStage. The contemporary group is dbt, SQLMesh, Dataform, Snowflake, Databricks Lakeflow, Power Query, Azure and Fabric Data Factory, and the ingestion services Fivetran and Estuary. The orchestrators Airflow, Dagster and Prefect are taken separately below.

A feature counts here only where it holds. Many exist only in one kind of object, or one mode of load. Where that is so, the tables say so.

**Loading**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 1. Stage, then apply in one step | Teradata MultiLoad applies from work tables; Oracle Data Integrator applies from a staging table in one transaction. Others commit in batches as they load. | Common for a single statement or model. dbt and Lakeflow publish a model in one step; SQLMesh promotes a plan only after its audits pass; Estuary commits transactionally. Fivetran checkpoints rather than applying in one step. |
| 2. Enforce the declared shape | Built into the engines: types, `NOT NULL`, primary and unique keys. | Types and `NOT NULL` are enforced; primary and unique keys mostly are not, on Snowflake and Databricks. dbt's contracts enforce what the platform supports, for SQL models. |
| 3. Reject a row that breaks a key | Standard for rows the database refused: Oracle `LOG ERRORS` (every null; duplicates on conventional inserts), Teradata error tables (primary-index duplicates and nulls), PowerCenter reject files, DataStage reject links, SSIS error outputs (row by row, without fast load). Each keeps the database's reason. Some paths still fail the whole statement. | Rare. Snowflake keeps rows with nulls in an error table and loads the rest; Azure Data Factory does the same for duplicate keys and nulls on SQL destinations. Elsewhere a duplicate is loaded, because keys are not enforced (dbt, SQLMesh, Dataform, Snowflake, Lakeflow), or resolved silently with the latest row winning (Fivetran, Estuary, incremental merges). A null is loaded and caught by a test after the table is written, or fails the whole load. |
| 4. Abort above a limit | Oracle `REJECT LIMIT` and Teradata `LOGGING ERRORS WITH LIMIT` count these rows and roll back above the limit. DataStage aborts after a count or a percentage; PowerCenter stops after a number of errors. Teradata's utility limits exclude duplicates, and SSIS has no limit for them. | Zero tolerance only: an enforced `not_null` in a dbt contract, Lakeflow's `expect_or_fail` and Estuary's schema fail on the first violation. Snowflake's limit is per file. dbt tests take thresholds, but run after the table is published. |
| 5. Guard against abnormal change | Kimball's screens against history; no tool found. No rebuild guard found. | No guard on the share of change found. Rebuild guards, opt-in per table: dbt `full_refresh: false`, Dataform `protected`, SQLMesh `disable_restatement`, Lakeflow `pipelines.reset.allowed`. A Fivetran re-sync keeps existing rows in its soft-delete and history modes. |

**Change and history**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 6. Write only rows that changed | DataStage Change Capture, PowerCenter dynamic lookups, Oracle Data Integrator incremental update, the SSIS slowly changing dimension transform. Each in the jobs that use it. | Only in history objects: dbt snapshots, SQLMesh type 2 models, Lakeflow change capture from snapshots. Ordinary incremental loads rewrite every matched row. Fivetran and Estuary take changes from the source rather than comparing. |
| 7. Carry deletes through | Oracle Data Integrator journals; SQL Server change data capture. By hand elsewhere. | Snowflake streams and dynamic tables; Lakeflow change capture; Estuary from change data capture; Fivetran as soft deletes, where the connector captures them. dbt snapshots and SQLMesh type 2 models by configuration. Full rebuilds, by rebuilding. |
| 8. Keep change datetimes and history | Kept by the engine: Teradata temporal tables, Oracle Flashback Data Archive, SQL Server temporal tables. Type 2 wizards and stages in the ETL tools. | dbt snapshots, SQLMesh type 2 models, Lakeflow change capture, Fivetran history mode. Fivetran stamps every row with its sync datetime. |

**Running**

| Expectation | Historical tools | Contemporary tools |
|---|---|---|
| 9. Record each load | PowerCenter and DataStage keep row counts per run; SSIS logs execution. | Lakeflow event log, Snowflake query history, dbt run results, Fivetran sync logs, Estuary statistics. |
| 10. Make a rerun safe | PowerCenter resumes from a checkpoint; DataStage sequences restart; MultiLoad restarts its apply. | dbt `retry`; SQLMesh records the intervals it has processed; Snowflake `COPY` skips files it has loaded; Fivetran and Estuary resume from their checkpoints. |
| 11. Order the work by its dependencies | Declared by hand: precedence constraints, workflow links, load plans. | Inferred from the code in dbt, SQLMesh, Dataform and Lakeflow. |
| 12. Contain a failure | By configuration: SSIS precedence constraints, workflow link conditions. | Mostly standard: a failure skips its descendants and the rest continue. |
| 13. Keep the resume point | PowerCenter saves mapping variables only when a session succeeds; Oracle Data Integrator journals; SQL Server change tracking. | Snowflake streams advance only on commit; SQLMesh records processed intervals; Fivetran and Estuary keep their own cursors and checkpoints; dbt microbatch by configuration. By hand in classic dbt and Dataform incremental models. |
| 14. Test the data | Add-ons: DataStage data rules, PowerCenter data validation. | Built in: dbt tests, SQLMesh audits, Dataform assertions, Lakeflow expectations. Most run after the table is written. |

**Orchestrators**

Airflow, Dagster and Prefect do not manage loading. They run the code that does, and the first eight expectations are left to it. What they manage is the running of the work.

| Expectation | Airflow | Dagster | Prefect |
|---|---|---|---|
| 9. Record each load | Runs and task states; row counts by hand. | Runs and asset materialisations; row counts by hand. | Runs and events; row counts by hand. |
| 11. Order by dependencies | Declared. | Inferred from asset inputs, or declared. | Inferred from data flow at run time. |
| 12. Contain a failure | Trigger rules: by default a task whose upstream failed does not run. | Steps downstream of a failure are skipped. | A task whose upstream failed does not run. |
| 14. Test the data | By configuration. | Asset checks, which can block downstream work. | By hand. |

The survey was made in December 2026, from each vendor's documentation. The [full survey](/contract/survey/) gives each tool's grade on each expectation, with the scope it holds for and a source for every finding.

## We need a contract

The survey shows these expectations are widely understood and widely wanted. Nearly every one has been built somewhere, much of it twenty years ago. But they are left to the engineer, or met in part, for one kind of object or one mode of load. None of the tools surveyed meets all fourteen, and none holds them across the whole cycle of a table: its first load, every incremental load, a rebuild and a rerun.

Being met in parts is harder to work with than it sounds, because each part comes attached to a choice. In dbt, a table that compares its rows before writing them must be a snapshot, which also takes on history and a different shape; an ordinary incremental model rewrites every matched row, and a rebuild compares nothing. SQLMesh compares rows only in its type 2 models, and Lakeflow only in change capture from snapshots. Fivetran carries deletes through only where the connector captures them. To get one guarantee, the engineer chooses a kind of object, and with it accepts whatever else that object does, or leaves out. Change the choice later, and the guarantees change with it.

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

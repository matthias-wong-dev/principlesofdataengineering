---
title: The data engineering contract
nav_title: The data engineering contract
url: /contract/
weight: 0
label: Contract · Open specification
lede: What a data engineering framework must provide on any engine and in any language.
description: What a data engineering framework must provide on any engine and in any language. An opening essay and four sheets, for tables, files, pipelines, and tests and assumptions.
---

## We lack a contract

Our field lacks a contract.

By a contract, we mean an agreement on the mechanics of a pipeline that no one should have to reinvent: staging, merging, rejecting bad rows, keeping history, recording changes, ordering dependencies and resuming after a failure. Electrical engineering has standards of this kind. Voltages, wiring colours, earthing and circuit breakers are agreed in advance, so an electrician can walk into any building and know what to expect.

Data engineers should be able to expect the same on any platform, provided by the platform or by a framework built on it. What a data engineer should never have to do is reinvent the machinery of record-keeping just to load a spreadsheet.

## Kimball's standards

Ralph Kimball and his colleagues described most of these practices more than twenty years ago. *The Data Warehouse ETL Toolkit* (Kimball and Caserta, 2004) set out the subsystems every warehouse needs, revised in 2007 as [34 subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/). Among them are change data capture, data cleansing, error event tracking, an audit dimension, a slowly changing dimension manager, a surrogate key generator, a job scheduler, recovery and restart, and lineage and dependency.

In 2007, Kimball's [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/) described quality screens: tests run inside the load on columns, on structures such as primary keys, and on business rules. Each failure is recorded as a row in an [error event schema](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/error-event-schema/), with the screen, the record and the reason. Each screen has an action: halt the process, send the record to a suspense file, or tag it and let it through. Some screens compare a load with history, such as a total that should not move by more than 10% from one month to the next.

Kimball's preferences differ from this contract in places. He favoured tagging a bad record and letting it through, where this contract sets it aside. Most of what follows, however, has a source in his work. The difference is one of responsibility: Kimball described standards for each team to build to, and the contract describes what a framework provides.

## Fifteen expectations

Taken together, Kimball's subsystems and later practice give fifteen expectations of a data engineering framework.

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

We surveyed fourteen tools to see which provide each expectation: five historical tools, first released before 2010, and nine contemporary tools, first released in 2010 or later. The [summary](/contract/survey/#summary) gives the results for each expectation, and each tool has a page of its own.

The survey shows that these expectations matter. Every one except the change threshold is provided, in full or in part, by at least half the tools surveyed, and the historical tools provided many of them as standard.

It also shows that some have been lost. Setting aside a row with a duplicate key or a null, and keeping it with the reason, was routine in the historical tools. Among the contemporary tools it is uncommon. Comparing rows to write only those that changed was a standard stage, and is now found mainly in history objects such as dbt snapshots.

Where an expectation is not provided, engineers build it by hand. Where it is provided in part, it is tied to one kind of object, one mode of load or one language. In dbt, for example, a table records when its rows changed only if it is a snapshot. Each team fills the gaps in its own way, and fills them again on the next platform.

## We need a contract

When these expectations are not met, duplicates reach the target, deletes are not carried through, and a failed load can leave a table partly written. A new engineer has no written statement of what to expect, and no way to tell which gaps a platform leaves.

Data contracts agree schemas and expectations between the producers and consumers of data. They describe the data. They do not describe what a framework must do once an engineer has declared a table's keys.

We propose that these expectations be written down as a contract.

## What does a contract look like?

A contract is an agreement that these common standards of data engineering are clearly defined and, where possible, met. It sets out what the engineer declares, and what the framework provides in return.

The engineer **declares** the table: what it represents, its keys, any surrogate identity, the columns that must not be null, whether it loads incrementally, and whether it keeps history. The engineer also writes the logic that produces the rows.

The framework **provides** what follows from the declaration. Given a primary key, it stages and validates the load, rejects rows that break the key, compares rows with the target, applies changes and deletes, records change datetimes, keeps history where declared, orders the load and keeps its bookmark.

The contract does not specify how a framework meets these expectations. It is independent of engine and language, so that the same declaration gives the same result whether the table is built in T-SQL or Python, and each framework can meet it in the way that suits its platform.

## What a contract addresses

The following examples show common problems that a contract addresses.

### Controlling change

A batch load that controls change follows a known pattern. The incoming data is staged and compared with the target on its keys, to find new and changed rows. An anti-join finds rows that have been removed. The changes are merged, the deletes applied, and the datetime of each insert, update and delete recorded.

These have been standard practice since the first data warehouses. Pipelines can work without them for a time, but problems accumulate. With a contract, an engineer joining a team knows which of these to expect and, where they are not provided, which problems to anticipate.

### Rejecting a stray row

Most pipelines eventually receive a row that duplicates a primary key. In most cases, stopping ten thousand rows because of one violation is a poor outcome: the business does not get its data because of one stray row. The usual remedy is to reject the row, keep it with the reason, and load the rest.

This is not right for every table. A table that must balance, such as a ledger, should not be published with a row missing, and its engineer declares that a violation aborts the load. Rejection is the right default for many tables, and engineers should not need to build it separately on each engine.

### Loading incrementally

An incremental load needs two things: a bookmark recording when the table last loaded successfully, and a record of how its sources have changed, so that the bookmark can be compared with upstream data to select the changed rows.

Without these, engineers use proxies, such as the latest update datetime already in the target. This works in simple cases. When a load fails or data arrives late, such proxies are hard to untangle. With a contract, the framework provides the bookmark and the change records, and the incremental pattern can be applied directly.

### Defining tests and assumptions

Automated testing is part of any engineering framework, and many data engineering frameworks provide parts of it. The contract sets out what is expected of it.

Checks in data engineering answer two different questions, which are often combined:

- Was it built correctly? This is a test.
- Does the data still match what it was built for? This is an assumption.

A failing test means the logic is wrong, and the engineer corrects the code. A failing assumption means the data has changed, and someone, often with the business, needs to examine it. The code may be correct.

A test compares an expected result with an actual result, each calculated independently, and passes when they agree. An assumption returns the rows that contradict something believed about the data, and passes when it returns none. Either could be written as the other, but doing so obscures who needs to act.

Engineers should not need to write their own comparisons of expected and actual results, or separate logging for each check. The contract defines tests and assumptions, so that a framework can provide the means of running, comparing, recording and acting on them.

## An open specification

We propose an open specification for data engineering. It states, in plain language, what an engineer declares, such as primary keys, unique keys, identity, columns that must not be null, dependencies and history, and what a framework should provide in return. It also makes clear where a framework does not.

It is set out in four sheets: [Tables](/contract/tables/), [Files](/contract/files/), [Pipelines](/contract/pipelines/), and [Tests and assumptions](/contract/tests/). In them, *must* is a requirement, and *should* is a default that a framework may depart from only for a stated reason.

The contract states what must hold, not how. Each implementation can therefore use the best of its platform. On SQL Server, system-versioned temporal tables record when each version of a row was valid. On Databricks, Delta Lake's change data feed records each change to a row and the commit that made it. On Snowflake, streams record the rows changed since they were last read. Where a platform has no such feature, the framework builds it. The declarations and the guarantees are the same on every platform.

SQL works the same way. A query states the result, and each engine chooses its own plan. When a framework is the standard, it must behave the same on every platform, and it tends to use only what every platform shares. When a contract is the standard, each implementation can be built for its own platform.

The aim is a shared standard for data engineers across the major platforms, which frameworks can be built to meet. If it is not adopted, it still records what engineers can reasonably expect.

The contract is published under [CC BY 4.0](/licence/). Anyone may copy, adapt and implement it, including commercially, with credit. The name *The Data Engineering Contract* refers only to the versions published here.

A [self-assessment](/contract/self-assessment/) states each expectation as a statement about a platform, with an observable check.

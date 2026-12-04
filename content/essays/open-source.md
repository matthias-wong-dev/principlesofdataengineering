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

We have implemented the contract on Microsoft Fabric, as an open-source framework, [Weaver](https://weaverstack.dev/). Weaver implements all fifteen expectations, and follows the standards Kimball set out in his [subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) and his [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/). It applies the same contract whether a table is written in Python or SQL. The contract is declared in a comment block at the top of each file, and Weaver generates the staging, comparison, rejection, logging and bookmarks from it.

Fabric was chosen because it is the platform we use at work. Nothing in the contract is specific to Fabric, and it could be implemented on other platforms in the same way.

## What was once routine

Much of this was standard practice twenty years ago. A load set aside a row with a duplicate key or a missing value, kept it with the database's reason, and loaded the rest; above a limit, it stopped. Change was detected by comparing rows. A bookmark moved only when a load succeeded. Informatica PowerCenter, IBM DataStage, Oracle and Teradata provided these features, and Kimball described them as standards.

With the move to cloud platforms and SQL-first frameworks, much of this was left to the engineer, or provided only for particular kinds of object. Weaver does not introduce new practice. It provides the earlier practice by default, for every table, in every mode of load, in SQL or Python.

## Isn't this what dbt provides?

In part. The [survey](/contract/#how-tools-have-met-them) shows that many tools, historical and contemporary, implement these expectations in parts. dbt is one of them. It is examined here in more detail because it is the most widely used.

dbt brought software engineering practice to analytics: version control, modular SQL, dependency management, testing and documentation. It raised the standard of the field, and much of the contract builds on the practices it made common.

dbt and the contract divide responsibility differently. dbt asks the engineer to describe how data is transformed and how the result is tested. The contract asks the engineer to declare what must be true of a table, and expects the framework to provide the mechanics. dbt's model contracts can declare columns, types and constraints, but they describe a model's shape. They do not provide the mechanics that make the constraints hold.

As of the end of 2026, there are several areas where the contract asks for something dbt does not provide.

### Language

dbt is primarily a SQL transformation framework. Python models are supported on some platforms, but not in Microsoft's adapters for Fabric. The survey found the same pattern elsewhere: most of these features apply to SQL.

Much data engineering is done in Python: calling an API, reading an unusual file format, parsing a document or extracting data from a published workbook. This is usually where a pipeline begins.

dbt was designed as the transformation layer, with ingestion left to other tools. The contract covers the whole pipeline, including acquisition. Data acquired from outside often has no reliable change datetimes, so acquisition needs to record when data arrived and when it changed, and to keep any change information the source provides. If acquisition is outside the framework, the record of change starts later than it should. Acquired files need the same record: what arrived, when, and what changed.

A typical project is therefore split: Python notebooks for ingestion, a Spark SQL project for the silver layer, and a SQL project for the gold layer. Each has its own conventions, and they do not join up at the boundaries, although the data passes through all three. The contract applies to a table whatever language defines it.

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

## Purpose

dbt has had a large and lasting effect on data engineering, and this comparison is not intended to diminish it. It is a statement of where current tools, dbt among them, leave gaps against the contract.

If dbt or another widely used framework closed these gaps across the major platforms and languages, Weaver would be less necessary. It was built because we needed an end-to-end pipeline that meets the contract, without adding layers of macros to an existing framework.

Weaver is offered as one implementation of the contract. Others, on other platforms, would be welcome.

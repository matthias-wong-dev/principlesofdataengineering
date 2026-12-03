---
title: Open-source implementation
url: /open-source/
label: Open source
lede: An expectation for data engineering frameworks.
description: The data engineering contract implemented on an industry platform, and how it differs from what dbt provides.
---

## A new expectation

In [The data engineering contract](/contract/), we saw [fourteen expectations](/contract/#fourteen-expectations) of a data engineering framework, most of them set out by Kimball twenty years ago. They are important, and they are widely implemented, but in parts: for one kind of object, one mode of load, or one language, and often left to the engineer. In practice, they need to be implemented in full on the major platforms.

This means that a data engineer should be able to walk into a platform, declare a primary key in plain language, and expect all the standard machinery to be handled, and optimised.

I have implemented this on Microsoft Fabric as a first example, through an open-source data engineering framework, [Weaver](https://weaverstack.dev/). Weaver implements all fourteen expectations, and meets the spirit of the standards Kimball set out in his [subsystems of ETL](https://www.kimballgroup.com/2007/10/subsystems-of-etl-revisited/) and his [architecture for data quality](https://www.kimballgroup.com/2007/10/white-paper-an-architecture-for-data-quality/). It does not care whether a table is written in Python or SQL. The contract is declared in a comment block at the top of the file, and Weaver creates all the machinery underneath that serious engineering expects.

Why Fabric? No reason, except that it is the platform I happened to be using, and I need it for work.

There is nothing to stop the same contract being implemented on other platforms. It should be relatively straightforward, and it would allow the major platforms to share the same standard of data engineering.

## Returning to what was routine

None of this is new. Twenty years ago, much of it was routine. A load set aside a row with a duplicate key or a missing value, kept it with the database's reason, and loaded the rest; above a limit, it stopped. Change was detected by comparing rows. A resume point moved only when a load succeeded. Informatica, DataStage, Oracle and Teradata did these things, and Kimball wrote them down as standards.

In the move to cloud platforms and SQL-first frameworks, much of it was left to the engineer, or kept only for particular kinds of object. Weaver is not an invention. It is an attempt to return to what we once accepted as routine, and to make it the default again: for every table, in every mode of load, in SQL or Python.

## Isn't this what dbt provides?

Partly. And this is why specifying a contract is helpful.

The [survey](/contract/#how-tools-have-met-them) shows that many tools implement these standards in parts, historical and contemporary alike. dbt is not the only one, but it is the most influential, so it is worth looking at closely how it implements them, and where it stops.

dbt has been tremendously influential. It brought software engineering discipline to analytics: version control, modular SQL, dependency management, testing and documentation. It raised the standard of the whole field, and much of what follows would be harder to argue without it.

dbt asks the engineer to describe how data is transformed, and how the result is tested. The contract asks the engineer to declare what must be true of a table, and expects the framework to supply the machinery. The two divide the responsibility differently. Even dbt's model contracts, which can declare constraints, are about a model's shape: its columns, types and constraints. They do not supply the machinery that makes those constraints hold.

And there are a few areas the contract asks for that dbt, as it stands at the end of 2026, does not yet provide.

### Beyond SQL

The most obvious gap is language, and it is not only dbt's: the survey found the guarantees that exist are mostly built for SQL. dbt is primarily a SQL transformation framework. Python models are supported on selected platforms, but not in Microsoft's adapters for Fabric.

But much of data engineering cannot be done in SQL. Calling an API, reading an awkward file format, parsing a document, unpicking a published workbook: this is Python work, and it is where most pipelines begin.

dbt was designed as the transformation layer, leaving ingestion to other tools. That is a reasonable choice for a tool. But the contract covers the whole pipeline, including the parts outside any one tool.

Where a pipeline begins is where the guarantees matter most. Data acquired from outside does not necessarily carry reliable change datetimes. Acquisition needs to record when data arrived and when it changed, and, where the source provides its own change information, preserve it. If the first stage sits outside the framework, the record of change starts too late.

Data engineering is also broader than tables. Acquired files need the same guarantees: what arrived, when, and what changed.

So a typical project ends up in pieces: Python notebooks for ingestion, a Spark SQL project for Silver, a SQL project for Gold. Each has its own standard, and the boundaries between them rarely join up. Yet it is one pipeline, with changes propagating through it. A table is a table, whatever language it is defined through, and it deserves the same guarantees.

### The engineering depends on how the table is loaded

In dbt, the engineering a table receives depends on how it is materialised.

A table model is rebuilt on every run. It does not, by itself, preserve when its rows changed. To merge, and so control change, you supply a unique key, but only for an incremental model. And a `unique_key` tells dbt how to match incoming rows to existing ones. It does not make them unique. Rows that disappear from the source are not deleted unless you handle them separately. To track history over time, you use a snapshot, which is another resource altogether, and changes the shape of the table entirely.

These gaps can be patched with macros and custom strategies, and no doubt some power users have done so. But that is not the same as saying, "This is my primary key. I expect the framework to keep my table safe against known engineering failures."

### Fault tolerance

dbt tests run after a model is built. When a uniqueness test fails, the duplicate rows are already in the table. dbt can stop the models downstream from running, and it can store the failing rows for inspection. But anything that reads the table directly, such as a report, already sees the duplicate, and it stays there until someone fixes it.

Incremental models are the worst affected. Once a duplicate is in, later loads will not take it out: they only insert and update. It stays until someone rebuilds the table.

Faced with a violation, a data engineer needs one of two outcomes: reject the offending rows and let the rest through, or abort the load and leave the table as it was. dbt's tests offer neither. Whatever the test's severity, the error is already in the table. Failing the test stops the models downstream, and the business goes without its data. Relaxing it to a warning lets the duplicate flow on.

Declared constraints do not close the gap. On many analytical platforms, including Fabric, primary and unique keys can be declared but are not enforced. Where a constraint is enforced, a violation fails the whole statement. That is an abort, but there is still no way to reject the offending row.

Fault tolerance is an engineering principle, and where it takes second place, a large pipeline will inevitably run into operational problems.

This was once routine. As the [survey](/contract/#how-tools-have-met-them) shows, Oracle, Teradata, Informatica PowerCenter and IBM DataStage set aside the rows the database refused for a duplicate key or a null, kept them with the reason, and loaded the rest. Among today's tools it is rare.

The contract asks for something different: check the incoming rows before the target is touched, reject the ones that break the declaration, keep them with the reason, and let the rest continue; or, where the engineer declares it, abort and leave the table untouched. As the contract describes in [rejecting a stray row](/contract/#rejecting-a-stray-row), both should come built in, with rejection as the default, not something each engineer builds.

### A partial treatment of incremental loads

Pipeline state is not available as data, and in particular, there is no bookmark. As the [contract](/contract/#loading-incrementally) describes, an incremental load needs a resume point. Without one, other columns, such as source datetimes, are used as a proxy. But a source datetime is not a resume point. It is information about the source data. And it starts to break down when a table draws from several sources through complex joins.

Even a "row update datetime" injected into the target does not solve it. If it is included when rows are compared, every row appears to change. And even if it is applied correctly, it cannot account for a load that only deleted data, made no changes, or loaded only partially.

These sound like edge cases, but they are not. They are engineering realities that every pipeline eventually meets.

dbt's newer microbatch strategy divides the work into windows of event time, with a lookback for late data, and can retry the batches that fail. Its documentation even speaks of a bookmark. But it answers a different question: which window of event time to process next, not where the pipeline last successfully began reading its sources.

Event time describes the data, and a consumption point describes the pipeline. Microbatch relies on event time. It is still a proxy.

The outcome is that a data engineer either accepts a fragile incremental load, or invents machinery around it to compensate.

Yet the answer is simple: keep a record of when each table last began reading its sources on a successful load, and start the next incremental batch from there.

## Towards new standards

This is not to downplay the importance of dbt, or its significance for our industry. It has been transformative, and that should be recognised.

But it is a statement of where data engineering, and the tools we have today, still have gaps, and of the direction we need to take to close them.

Nothing would bring me more joy than seeing dbt close these gaps across the major platforms and languages. It would mean I don't have to do the work.

I have offered Weaver as an example of what that work looks like. People have asked whether I should be creating another framework when dbt is already so widely used. The simple answer is that I had to. There was no other choice, because I need an end-to-end pipeline I can rely on, and I don't want to make it more complex than it already is with layers of macros.

If a few other people find it helpful, that would be great. If the contract is extended to other platforms, even better. But if not, I hope it can serve as an example of the data engineering we should expect.

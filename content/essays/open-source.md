---
title: Open-source implementation
url: /open-source/
label: Open source
lede: An expectation for data engineering frameworks.
description: The data engineering contract implemented on an industry platform, and how it differs from what dbt provides.
---

## A new expectation

In [The data engineering contract](/contract/), I argued that data engineering has shared standards that no one should have to reinvent. In practice, those standards need to be implemented on the major platforms.

This means that a data engineer should be able to walk into a platform, declare a primary key in plain language, and expect all the standard machinery to be handled, and optimised.

I have implemented this on Microsoft Fabric as a first example, through an open-source data engineering framework, [Weaver](https://weaverstack.dev/). Weaver does not care whether a table is written in Python or SQL. The contract is declared in a comment block at the top of the file, and Weaver creates all the machinery underneath that serious engineering expects.

Why Fabric? No reason, except that it is the platform I happened to be using, and I need it for work. And at work, I need proper engineering.

There is nothing to stop the same code base being ported to other platforms. It should be relatively straightforward, and it would allow the major platforms to share the same standard of data engineering.

## Isn't this what dbt provides?

Partly. And this is why specifying a contract is helpful.

dbt has been tremendously influential. It brought software engineering discipline to analytics: version control, modular SQL, dependency management, testing and documentation. It raised the standard of the whole field, and much of what follows would be harder to argue without it.

But measured against the contract, there are a few areas where it falls short.

### The engineering depends on how the table is loaded

We have learned, the hard way, that every table needs the same guarantees. In dbt, the engineering a table receives depends on how it is materialised.

A table model is rebuilt on every run, with no record of when its rows changed. To merge, and so control change, you supply a unique key, but only for an incremental model, and rows that disappear from the source are not deleted unless you handle them separately. To track history over time, you use a snapshot, which is another resource altogether, and changes the shape of the table entirely.

These gaps can be patched with macros and custom strategies, and no doubt some power users have done so. But that is not the same as saying, "This is my primary key. I expect the framework to keep my table safe against known engineering failures."

### Constrained to SQL

dbt is a SQL framework first. Python models exist on some platforms, but with narrower support, and not at all on Fabric. Yet data engineering is broader than SQL. It includes Python. It is also broader than tables: it includes files. All of these need the same engineering guarantees.

Work done outside dbt sits outside its guarantees, and the engineer has to build them again. The boundaries rarely join up smoothly. Bronze ingestion in Python, a Spark SQL project for Silver and a SQL project for Gold are treated as separate concerns, when they are really one pipeline, with changes propagating through it.

### A partial treatment of incremental loads

Pipeline state is not available as data, and in particular, there is no bookmark. As the [contract](/contract/#loading-incrementally) describes, an incremental load needs a resume point. Without one, other columns, such as source datetimes, are used as a proxy. But a source datetime is not a resume point. It is information about the source data. And it starts to break down when a table draws from several sources through complex joins.

Even a "row update datetime" injected into the target does not solve it. If it is included when rows are compared, every row appears to change. And even if it is applied correctly, it cannot account for a load that only deleted data, made no changes, or loaded only partially.

These sound like edge cases, but they are not. They are engineering realities that every pipeline eventually meets. dbt's newer microbatch strategy processes recent windows by event time, but each run recomputes its window from the current time; it does not resume from a recorded point. It is still a proxy.

The outcome is that a data engineer either accepts a compromised incremental load, or invents machinery around it to compensate.

Yet the answer is simple: keep a record of when each table last began reading its sources on a successful load, and start the next incremental batch from there.

## Towards new standards

This is not to downplay the importance of dbt, or its significance for our industry. It has been transformative, and that should be recognised.

But it is a statement of where data engineering, and the tools we have today, still have gaps, and of the direction we need to take to close them.

Whether that comes in the next version of dbt or in a new framework, closing these gaps will let data engineers worry less about machinery, and more about the business logic that rightly defines our craft.

---
title: The data engineering contract
nav_title: The data engineering contract
url: /contract/
weight: 0
label: Contract · Draft 0.1
lede: What a framework must satisfy to be a data engineering framework, whatever the language or engine.
description: What a framework must satisfy to be a data engineering framework, whatever the language or engine. An opening essay and three sheets, for tables, files and pipelines.
---

Data engineering has learned its lessons the hard way.

A load ran twice and doubled the month's revenue. A source dropped half its rows overnight, and the pipeline faithfully deleted them from the warehouse. A customer was removed upstream, and no table downstream ever heard about it. A load failed, was rerun the next morning, and quietly skipped the window it had missed. A report changed and no one could say what had changed, or when.

Every experienced engineer has lived through some of these, and the remedies are well known. Stage the incoming data before touching the target. Compare on the key, and apply only genuine changes. Stop when a change is abnormally large. Reject the bad rows, and let the good ones through. Keep history, so that downstream tables know what changed. Record what happened. Move the bookmark only when the load succeeds.

None of this is advanced. Every one of these is basic engineering. What is missing is a guarantee. Each team rebuilds these remedies table by table and platform by platform, and each rebuild is another chance to get one wrong. The lessons were learned, but they were never written down as something a framework owes the engineer.

This is an attempt to write them down.

## A table is a table

A production table needs the same things whether Python, Spark SQL or T-SQL populates it: staging, primary keys, change detection, merging, auditing, and the ability to resume safely after a failure. These are not features of a language. They are data engineering requirements.

Yet in practice the standard changes when the language does. The table loaded by a SQL framework gets staged merges and tests. The table beside it, loaded by a Python notebook, gets whatever its author had time to write. The same happens between engines, between platforms, and between teams on the same platform.

The table does not know which language filled it, and its consumers do not care. A table is a table. The same holds for a set of acquired files, and for the pipeline that runs them both.

## Declaration and guarantee

The contract divides the work between the engineer and the framework.

The engineer **declares** what only the engineer can know: what the object is, where it comes from, what makes a row unique, which values must exist, and whether a row that stops arriving should be deleted. The declaration is a short header at the top of the file, in the same form whatever the language below it.

What the framework can work out for itself, the engineer need not declare. The columns a query returns and the tables it reads are already in the code. Declaring them is optional, and a declaration replaces the inference where the inference would be wrong.

The framework **guarantees** what follows mechanically from that declaration. Given a primary key, it stages, compares, asserts uniqueness and existence, applies, keeps or discards history, maintains change datetimes, orders the load by its dependencies, logs, and keeps the bookmark. The engineer writes the logic that produces the rows. The framework does the plumbing.

This is the clause from the [manifesto](/manifesto/), stated properly:

> Declare the keys, and the plumbing should come for free, in any language.

Nothing in the contract says *how* a guarantee is met. It names no engine, storage format, or physical naming convention. A framework may meet it with stored procedures, Spark jobs, or a runtime library. What it may not do is leave a guarantee to each engineer and call the result a data engineering framework.

## Three sheets

The contract is written as three sheets, in the manner of an open specification:

| Sheet | Covers |
|---|---|
| [Tables](/contract/tables/) | A keyed or unkeyed table, loaded in full or incrementally, from any language. |
| [Files](/contract/files/) | A managed set of files, such as an acquired extract or a landing area. |
| [Pipelines](/contract/pipelines/) | The order objects load in, what happens when one fails, and the state the pipeline keeps about itself. |

Each sheet gives the declaration header, what each key means, and the guarantees a conforming framework must provide. The words **must**, **must not**, **should** and **may** carry their usual specification meanings: a *must* is a requirement, a *should* is a strong default that a framework may depart from only for a stated reason.

The headers follow [Weaver](https://weaverstack.dev/), an open-source implementation on Microsoft Fabric, because a specification is easier to argue with when something already satisfies it. But the contract belongs to no tool. Another framework may spell a key differently, or declare it in another place, and still conform, so long as the same declaration produces the same guarantees.

A framework that provides only some of the guarantees is not wrong to exist. It is incomplete, and the contract says exactly where. That is its purpose: an engineer arriving on any platform can hold it against the sheets and know what has been given, and what must still be built.

## What the contract is not

It is not a data contract in the usual sense, an agreement between a producer and a consumer about what the data will look like. A data contract describes the data. This contract describes what a framework must *do* with it.

Nor is it a methodology. It does not tell the engineer how to model a business, which tables to build, or whether a dimension should be a snapshot. Those are questions for the [theory](/theory/) and for judgement. The contract covers the part of the work that should never need judgement twice.

## Draft 0.1

This is a first draft. Some guarantees will prove too strong, some too weak, and some are missing. The reasoning behind each is set out in the book, chiefly in [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/), [Tracking changes](/docs/efficient-stable-pipeline/tracking-changes/) and [Fault tolerance](/docs/quality-reliability/fault-tolerance/). Where a sheet and the book disagree, that is a fault in the sheet, and worth reporting.

The sheets follow.

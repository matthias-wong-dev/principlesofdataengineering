---
title: The data engineering contract
nav_title: The data engineering contract
url: /contract/
weight: 0
label: Contract · Draft 0.1
lede: What a framework must satisfy to be a data engineering framework, whatever the language or engine.
description: What a framework must satisfy to be a data engineering framework, whatever the language or engine. An opening essay and three sheets, for tables, files and pipelines.
---

## We lack a contract

Our field lacks a contract. Again, we should be clear about what this means.

There are tools, and many of them do a great deal. dbt brings incremental models, snapshots and tests. Modern engines offer `MERGE`, change feeds and time travel. Orchestrators order dependencies and retry failures. But what a tool provides is what its vendor chose to expose, and it changes with the tool. Move from one to another, and the engineer must find out again what is given and what must be built.

There are data contracts: a growing practice of agreeing schemas and expectations between the producers and consumers of data. They describe the data. They do not say what a framework must do with it.

And there is Kimball's account of the subsystems every warehouse needs: change data capture, surrogate keys, slowly changing dimensions, error handling, auditing, dependency management. It is the nearest thing we have to a contract, and anyone who knows it will recognise much of what follows. But it is a list of things for each team to build, not a set of guarantees a framework owes.

All of these are valuable, and each has shaped how we work. But none is an agreed set of expectations that every data engineering framework must meet.

## Do we need a contract?

Yes, for two reasons.

### A table is a table

A production table needs the same things whether Python, Spark SQL or T-SQL populates it: staging, primary keys, change detection, merging, auditing, and the ability to resume safely after a failure. These are not features of a language. They are data engineering requirements.

Yet in practice the standard changes when the language does. The table loaded by a SQL framework gets staged merges and tests. The table beside it, loaded by a Python notebook, gets whatever its author had time to write.

The table does not know which language filled it, and its consumers do not care. A table is a table.

### Every platform is a discovery exercise

Without a contract, joining a team or a platform begins with discovery. What does this framework do when a key is duplicated? Does it keep history? What happens when a load fails halfway? Each answer has to be found, often the hard way, and what is missing has to be built.

We have no way to look at a framework and say: this is what we expect, and if it is not first class, these are the problems we will run into.

## What does a contract look like?

A contract divides the work between the engineer and the framework.

The engineer **declares** what only the engineer can know: what the table represents, where it comes from, what makes a row unique, which values must exist, and whether a row that stops arriving should be deleted. The declaration is a short header at the top of the file, the same whatever the language below it. What the framework can work out for itself, such as the columns a query returns or the tables it reads, need not be declared.

The framework **guarantees** what follows from the declaration. Given a primary key, it stages, compares, rejects, applies, keeps history, records change datetimes, orders the load and keeps the bookmark. The engineer writes the logic that produces the rows. The framework does the plumbing.

The first clause is the one from the [manifesto](/manifesto/):

> Declare the keys, and the plumbing should come for free, in any language.

The contract does not say how a guarantee is met. It names no engine, storage format or language. A framework may meet it however it likes. What it may not do is leave a guarantee to each engineer, and still call itself a data engineering framework.

## Testing the contract

A contract earns its place the same way a theory does: by being useful on an ordinary working day. Here are three cases.

### Controlling change

A batch load that controls its changes follows a known pattern. Stage the incoming data. Compare it with the target on the keys, to find what is new and what has changed. Anti-join to find what has gone. Merge the changes, apply the deletes, and along the way record when each row was inserted, updated and deleted.

These have been the basics of data engineering since the first data warehouses. We know that pipelines work up to a point without them, and then start paying the price, usually sooner rather than later.

If we need them, why does every data engineer learn them from scratch, rather than find them built in? Why can't we look at any data engineering framework and say, "This is what we expect. If it is not first class, these are the problems I am going to run into"?

### Rejecting a stray row

Every pipeline eventually meets a row that duplicates a primary key. In almost every case, stopping ten thousand rows because of one violation is a bad idea: the business does not get its data because of one stray row. Most often, the right thing to do is to reject the violation, keep it for attention, and let the rest continue.

Not in every case, certainly. But in many. And a data engineer should not need to hand-roll that default for every engine they touch.

### Loading incrementally

A proper incremental load needs two things. The first is a resume point: when the table last loaded successfully. The second is a record of how its sources have changed, so that the resume point can be compared with upstream data to pick up the changed rows.

This is basic. Without it, engineers fall back on proxies, such as the latest update datetime already in the target. That works for the easy cases. But things go wrong, and when they do, the proxies are a nightmare to untangle.

Every engineer needs this built in, not derived again from first principles.

## A first draft

The sheets that follow are my attempt to write the contract down, in three parts: [Tables](/contract/tables/), [Files](/contract/files/) and [Pipelines](/contract/pipelines/). Each gives the declaration, the guarantees a framework must provide, and tests that show whether it does. In them, *must* is a requirement, and *should* is a strong default that a framework may depart from only for a stated reason.

The declarations follow [Weaver](https://weaverstack.dev/), an open-source implementation, because a specification is easier to argue with when something already meets it. But the contract belongs to no tool.

This is a first draft. Some guarantees will prove too strong, some too weak, and some are missing. The reasoning behind each is in the book, chiefly in [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/), [Tracking changes](/docs/efficient-stable-pipeline/tracking-changes/) and [Fault tolerance](/docs/quality-reliability/fault-tolerance/). Where a sheet and the book disagree, that is a fault in the sheet, and worth reporting.

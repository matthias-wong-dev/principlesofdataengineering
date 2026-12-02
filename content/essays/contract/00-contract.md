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

We should be clear about what exists today.

There are tools, and many of them do a great deal. dbt brings incremental models, snapshots and tests. Modern engines offer `MERGE`, change feeds and time travel. Orchestrators order dependencies and retry failures. But what a tool provides is what its vendor chose to expose, and it changes with the tool. Move from one to another, and the engineer must find out again what is given and what must be built.

There are data contracts: a growing practice of agreeing schemas and expectations between the producers and consumers of data. dbt's model contracts do something similar for a single model, fixing its columns, types and constraints. Both describe the data, rather than what a framework must do with it.

And there is Kimball's account of the subsystems every warehouse needs: change data capture, surrogate keys, slowly changing dimensions, error handling, auditing, dependency management. It is the nearest thing we have to a contract, and anyone who knows it will recognise much of what follows. But it is a list of things for each team to build, not a set of guarantees a framework owes.

All of these are valuable, and each has shaped how we work. But none is an agreed set of expectations that every data engineering framework must meet.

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

---
title: Premise
url: /premise/
description: Data engineering lacks a theory and a contract. A theory is needed to judge quality; a contract is needed to work together.
lede: Data engineering lacks a theory and a contract.
label: Premise
---

Data engineering lacks a theory and a contract.

A theory is needed to judge quality. It is an account of the fundamentals: what data is, what it is for, and what data engineering does. Because it does not depend on any technology, it can be used to judge technology, and to say what makes one pipeline better than another beyond the fact that it runs.

A contract is needed to work together. It states what a data engineering framework should provide, whatever the tool, language or engine, so that an engineer working on a platform knows what to expect, and what is missing and must be built.

Data engineering has neither, not in a form that underpins the discipline.

Instead, it has tools, frameworks and methods. Look up data engineering today and you will find practical guidance on how to do the work in a particular environment: how to build a pipeline on this platform, how to model a table in that pattern, how to orchestrate, test and deploy with this year's stack. Much of it is good. But it is guidance on how, and it is tied to the tool or method it comes from. Each tool and method was developed to solve a particular problem. Neither the theory beneath them nor a contract between them has been written down.

## The missing theory

Data engineering has several methods: normalisation, dimensional modelling, Data Vault, functional data engineering and the ETL subsystems. Each covers part of the work, and each has its own idea of what is good. That idea is scoped to the method. Codd's criteria judge relational schemas, and Kimball's judge dimensional models. Neither judges the work as a whole, or gives a common basis for comparing methods.

In practice, the idea of what is good is also taught second. An engineer can learn dimensional modelling, with its stars, grain and slowly changing dimensions, without learning Kimball's reasons for them. The method is taught, and often the reason is not.

Music is different. Blues, classical and pop are distinct genres, each with its own conventions. Yet we can say what each is doing, and compare them, because music theory gives a language for quality that goes beyond any one genre.

Data engineering has its genres, but no such language.

A theory would provide it. It starts from what good data engineering is, and derives the methods from that. The reason then comes with the method, and the theory can be used to assess other methods as well.

## The missing contract

A data engineering contract is an agreement that the common standards of data engineering are clearly defined and, where possible, met by the framework rather than built by each engineer.

Other fields have such agreements. In electrical engineering, standard voltages, wiring colours, earthing and circuit breakers are agreed in advance, so that an electrician in any building knows what to expect and can see what is missing.

Data engineering has standards of this kind, but they are not written down as a contract. Once a table's keys are declared, experienced engineers know what should follow: duplicates set aside, changes detected and carried through, history kept where declared, loads run in dependency order, and a failed load safely rerun. Kimball described most of these more than twenty years ago. A [survey of fourteen tools](/contract/survey/) shows that most are provided somewhere, but usually in parts, for one kind of object or one mode of load, and mostly for SQL.

A tool provides what its vendor chooses to provide. So each team finds out, platform by platform, what it has been given and what it must build, and builds the same things again in the gaps. A contract is independent of any tool. With one, an engineer on any platform knows what to expect, and what is missing.

## Approach

Much of this already exists in the practice of experienced engineers, in what has been learned from failures, and in conventions that are followed but not written down. The work is to state it clearly.

That means starting again from first principles: what data is, and what data engineering is, stated so that what we do is connected to what we are trying to achieve.

The theory begins with a definition:

> Data is a fragment of reality captured by process.

Good data engineering, on this account, establishes a correspondence between business reality and its representation in data, and sustains it as reality changes.

The contract begins with the [fifteen expectations](/contract/#fifteen-expectations): what an engineer declares for a table, and what a framework should provide in return.

Some of this needs new terms, or existing terms used more precisely, to state what has long been assumed.

This is a first attempt, and parts of it will need correcting. The aim is a foundation that can be examined, argued with and improved. It is set out in full in [*Principles of Data Engineering*](/#book).

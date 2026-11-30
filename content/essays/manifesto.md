---
title: A manifesto for data engineering
url: /manifesto/
description: Data engineering needs a theory and a contract. A theory is necessary to determine quality; a contract is necessary to work together. The field has neither.
lede: Data engineering needs a theory and a contract.
label: Manifesto
aliases:
  - /problems/
---

Data engineering needs a theory and a contract.

A theory is necessary to determine quality. It is an understanding of the fundamentals—what data is, what it is for, what data engineering does—that goes beneath technology, and can therefore stand above technology as its judge. It determines what makes one pipeline better than another, beyond the fact that it runs.

A contract is necessary to work together. It says what a framework must satisfy to be a data engineering framework—whatever the tool, the language, or the engine—so that when an engineer works on a platform, we know exactly what to expect, and what is missing and needs filling in.

Data engineering has neither.

Instead, it has tools, frameworks, and methods. Look up data engineering today and you will find practical guidance on how to do the work in a particular environment: how to build a pipeline on this platform, how to model a table in that pattern, how to orchestrate, test, and deploy with this year's stack. Much of it is good. But it is guidance on *how*, and it is tied to the tool or method it comes from. Each tool and method grew to solve a local problem. What you will not find is the theory underneath them, or the contract between them.

## The missing theory

Consider the methods of data engineering. Normalisation, dimensional modelling, Data Vault, functional data engineering, the ETL subsystems: each is a way of doing part of the work, and each carries its own idea of good. But that idea of good is scoped to the method. Codd's criteria judge relational schemas; Kimball's judge dimensional models. None judges the work as a whole, or provides a common basis for judging between methods.

And in practice, the idea of good comes second. It is attached to the method, not the source of it. A data engineer can learn dimensional modelling—the stars, the grain, the slowly changing dimensions—without ever meeting Kimball's reasons for them. The method is taught; the reason is optional.

Music offers a comparison. Blues, baroque, jazz, and pop are genres, and each has its own sense of what sounds right. A musician can master a genre—its progressions, its rhythms, its conventions—and play it well, without ever knowing why it works. A genre cannot explain itself, or judge another genre. Music theory can. It explains why one chord pulls towards another and why tension wants release, and so why a piece works or fails in any genre—including genres no one has played yet.

Data engineering has genres. It does not yet have music theory.

A theory runs the other way. It starts with what good data engineering is, and derives the methods from it. Then the reason is not optional, because the method is its consequence. And it can judge any method, including ones it did not produce.

Theory is not entirely absent. Information-systems research has long studied the correspondence between data and reality, from William Kent's *Data and Reality* to Wand and Weber's ontological foundations. But that work is far removed from the daily practice of data engineering. It lives in journals; the discipline lives in tools.

## The missing contract

Nor is there a contract.

A data engineering contract is a set of basic expectations that every data engineering framework should meet—mechanically, without each engineer having to build them.

Electrical engineering has had this for a century. Standard voltages, colour-coded wiring, earthing, circuit breakers: these are agreed in advance, so an electrician can walk into any building and know what to expect, and what is missing or unsafe. No one negotiates them project by project. They were learned the hard way, often through fires, and written down so that no one would have to learn them again.

Data engineering has learned its lessons the hard way too. Declare a table's keys, and we know what should follow: duplicates caught, changes detected and propagated, history kept, dependencies ordered, a failed load safely rerun, what is known about quality recorded. Every experienced engineer knows these. None of them is guaranteed.

Instead, we have tools, and some cover more than others. But a tool is not a shared understanding between engineers; it is what one vendor happens to expose through its parameters. So every team discovers, platform by platform, what it has been given and what it must still build—and reinvents the wheel in the gaps.

A contract belongs to no tool, and every tool can be judged against it. With one, an engineer arriving on any platform knows exactly what to expect, and exactly what is missing and must be filled in.

## A fresh perspective

We already have most of this. It lives in the practice of experienced engineers, in the incidents we have learned from, in the conventions we enforce without writing down. What remains is to step back, think it through, and articulate it clearly.

This means reasoning again from first principles. What is data? What is data engineering? And formulating the answers in a way that connects what we are doing with what we are trying to do.

The theory begins with a definition:

> Data is a fragment of reality captured by process.

The contract begins with a clause:

> Declare the keys, and the plumbing should come for free, in any language.

It may take new terminology, or old terminology seen differently. New terms let us say what we have long assumed but never expressed. That is the nature of theory.

I believe a theory and a contract are what will take our discipline forward. This is a humble attempt, but I believe it is a solid one.

I present [*Principles of Data Engineering*](/book/).

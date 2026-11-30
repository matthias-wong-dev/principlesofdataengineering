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

Not having these does not mean the work stops. On the contrary, it generates more work: more pipelines, more tools, more fixes to the fixes. And from the inside, it looks fine. The pipelines run, the dashboards refresh, the backlog moves.

But step back, and the cost shows. Engineering conventions stop at SQL. Every team rebuilds the same plumbing, and gets it subtly wrong in its own way. Businesses ask why they pay so much for so little. And AI can now build pipelines faster than anyone can ask what the data means.

These are not separate problems. They are what a discipline looks like when it has methods but no theory, and tools but no contract.

## The missing theory

Consider its methods. Normalisation, dimensional modelling, Data Vault, functional data engineering, the ETL subsystems: each is a way of doing part of the work, and each carries its own idea of good. But that idea of good is scoped to the method. Codd's criteria judge relational schemas; Kimball's judge dimensional models. None judges the work as a whole, or provides a common basis for judging between methods.

And in practice, the idea of good comes second. It is attached to the method, not the source of it. A data engineer can learn dimensional modelling—the stars, the grain, the slowly changing dimensions—without ever meeting Kimball's reasons for them. The method is taught; the reason is optional.

This way of thinking is not entirely absent. Information-systems research has long studied the correspondence between data and reality, from William Kent's *Data and Reality* to Wand and Weber's ontological foundations. But that work is far removed from the daily practice of data engineering. It lives in journals; the discipline lives in tools.

A theory runs the other way. It starts with what good data engineering is, and derives the methods from it. Then the reason is not optional, because the method is its consequence. And it can judge any method, including ones it did not produce.

Good data engineering, on this view, has two fundamental obligations: establishing and sustaining correspondence.

First, establishing the correspondence between business reality and its representation in data, weighed against what the business intends to do with it. Second, sustaining that correspondence as reality changes: resiliently, efficiently, and under control.

From these, questions that no method answers on its own become answerable. What sort of dependencies are healthy, and what sort are not? If the source restates all of its data, what sort of changes do we allow to propagate? What sort of fragility needs testing, and what can be assumed?

## The missing contract

Nor is there a contract.

A data engineering contract is a set of basic expectations that every data engineering framework should meet—mechanically, without each engineer having to build them.

Electrical engineering has had this for a century. Standard voltages, colour-coded wiring, earthing, circuit breakers: these are agreed in advance, so an electrician can walk into any building and know what to expect, and what is missing or unsafe. No one negotiates them project by project. They were learned the hard way, often through fires, and written down so that no one would have to learn them again.

Data engineering has learned its lessons the hard way too. Declare a table's keys, and we know what should follow: duplicates caught, changes detected and propagated, history kept, dependencies ordered, a failed load safely rerun, what is known about quality recorded. Every experienced engineer knows these. None of them is guaranteed.

Instead, we have tools, and some cover more than others. But a tool is not a shared understanding between engineers; it is what one vendor happens to expose through its parameters. So every team discovers, platform by platform, what it has been given and what it must still build—and reinvents the wheel in the gaps.

A contract belongs to no tool, and every tool can be judged against it. With one, an engineer arriving on any platform knows exactly what to expect, and exactly what is missing and must be filled in.

Without one, every time I join a data team, I find myself explaining the same things again: what quality means, how a key protects a table, the basics of engineering robustness. Not because the team is weak, but because there is nothing shared to point to.

## A fresh perspective

We already have most of this. It lives in the practice of experienced engineers, in the incidents we have learned from, in the conventions we enforce without writing down. What remains is to step back, think it through, and say it plainly.

That means reasoning again from first principles. What is data? What is data engineering? And articulating the answers in a way that connects what we are doing with what we are trying to do.

The theory begins with a definition:

> Data is a fragment of reality captured by process.

The contract begins with a clause:

> Declare the keys, and the plumbing should come for free, in any language.

It may take new terminology, or old terminology seen differently. New terms let us say what we have long assumed but never expressed. That is the nature of theory.

I believe a theory and a contract are what will take our discipline forward. This is a humble attempt, but I believe it is a solid one.

I present *Principles of Data Engineering*.

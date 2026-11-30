---
title: A manifesto for data engineering
url: /manifesto/
description: Data engineering needs a theory and a contract. A theory is necessary to determine quality; a contract is necessary to work together. The field has neither.
lede: A theory to determine quality. A contract to work together.
label: Manifesto
aliases:
  - /problems/
---

Data engineering needs a theory and a contract.

A theory is necessary to determine quality. It is an understanding of the fundamentals—what data is, what it is for, what data engineering does—that goes beneath technology, and can therefore stand above technology as its judge. It determines what makes one pipeline better than another, beyond the fact that it runs.

A contract is necessary to work together. It says what a framework must satisfy to be a data engineering framework—whatever the tool, the language, or the engine—so that when an engineer works on a platform, we know exactly what to expect, and what is missing and needs filling in.

Data engineering has neither.

Not having these does not mean the work stops. On the contrary, it generates more work: more pipelines, more tools, more fixes to the fixes. And from the inside, it looks fine. The pipelines run, the dashboards refresh, the backlog moves.

But step back, and the symptoms appear.

## The uncomfortable symptoms

### Engineering standards stop at SQL

SQL carries decades of convention: keys, constraints, normal forms, the habits of the relational database. Move the same work into Python, a notebook, or a Spark job, and those conventions are left behind—as if the engineering were somehow different because the language is. Whether a load can safely run twice, whether a duplicate is caught, whether a late change is handled: these become matters of individual habit.

So every time I join a data team, I find myself explaining the same things again: what quality means, how a key protects a table, the basics of engineering robustness. Not because the team is weak, but because there is nothing shared to point to.

### Every data team rebuilds the same plumbing

Change detection. Deduplication. History tracking. Late-arriving records. Load dependencies. Every team builds these, and every team gets them subtly wrong in its own way.

Go to any platform and try to say: *this is the table's primary key—now handle the engineering in the background, because I should not have to think about it.* There is no tool where you can say that with confidence. So the plumbing is rebuilt, team by team, and its defects are rediscovered, one incident at a time.

### Businesses keep asking why they pay so much for so little

Organisations invest heavily in data capability and find the value slow to arrive. When they ask why, data teams answer with what they can count: pipelines built, dashboards delivered, tickets closed.

They cannot answer with what matters, because without a theory there is no way to say what good is. A pipeline that expresses the business and one that merely runs look the same on a status report. Quality that cannot be named cannot be demonstrated, and value that cannot be demonstrated is eventually questioned.

### AI builds pipelines faster than anyone can ask what the data means

AI can now write the code. It can produce in minutes a pipeline that once took a week.

But speed was never the hard part. Without a theory, there is no way to judge whether what AI produced is good. Without a contract, there is nothing to check it against. AI does not create these problems; it multiplies them. We are about to produce more pipelines, faster, whose quality no one can determine.

## The cause

Data engineering, as a discipline, has not articulated a theory for itself. And because its tools grew to solve local problems, it never established a contract.

Look up data engineering today and you will find tutorials on tools, guides to processes, comparisons of platforms, and patterns for particular stacks. What you will not find is the theory underneath them, or the contract between them.

### The missing theory

What data engineering has instead are practices: normalisation, dimensional modelling, Inmon's corporate information factory, Data Vault, functional data engineering. Each is tied to a method, and each carries within it criteria for telling good from bad—as every practice must. Kimball can tell a good dimensional model from a poor one.

What no practice can tell us is whether it is appropriate in the first place. Its idea of good is defined in its own terms, so it can judge how well the method is applied, but not whether the method should be applied at all. The means have become bound up with the ends, and so the means cannot be judged against them.

The criteria are not even first-class within their own practice. A data engineer can learn dimensional modelling—the stars, the grain, the slowly changing dimensions—without ever meeting Kimball's reasons for them. The method is taught; the reason is optional.

Unless this changes, every engineer will work from within the vision of their practice. The question is never *what is good engineering here?*, only *how would my method do it?*

What we need is not more practices, but principles that can decide on the practices themselves: a statement of what good data engineering is, against which every implementation of every practice—Inmon's, Kimball's, or anyone's—must be judged.

A theory runs the other way. It starts with what good data engineering is, and derives the methods from it. Then the reason is not optional, because the method is its consequence. And it can judge any method, including ones it did not produce.

On this view, good data engineering is preoccupied with two things. The *correspondence* between business reality and its representation in data—weighed against what the business intends to do with it. And *sustaining* that correspondence as reality changes over time: resiliently, efficiently, and under control.

From these, the questions no practice answers on its own become answerable. What sort of dependencies are healthy, and what sort are not? If the source restates all of its data, what sort of changes do we allow to propagate? What sort of fragility needs testing, and what can be assumed?

To be sure, this way of thinking is not entirely absent. Information-systems researchers have long reasoned about the correspondence between data and reality: William Kent's *Data and Reality*, Wand and Weber's ontological foundations, frameworks for the quality of conceptual models. But this work is far removed from the daily practice of data engineering. It lives in journals; the discipline lives in tools. And none of it reaches the pipeline, where the correspondence must be sustained.

### The missing contract

Nor is there a contract.

There are, of course, popular tools, and some cover more than others. But a tool is not a shared understanding between engineers. It is merely what a software vendor happens to expose through its parameters.

A contract is different. It is an abstraction that many tools—or none—may satisfy, and against which every tool is judged. It is an agreement between two data engineers, or between a data engineer and a software provider, about what a data engineering framework must do: how it identifies a record, how it detects and propagates change, how it keeps history, how it orders dependencies, how it recovers from failure, what it records about quality.

With a contract, an engineer arriving on any platform knows exactly what to expect, and exactly what is missing and must be filled in. Without one, every platform has to be learned from scratch, and every gap is found the hard way.

These things belong in a contract because they are the basics of data engineering. No one should be reinventing what we learned thirty years ago.

This is not a *data contract* in the sense the term is usually used—a schema agreed between a producer and a consumer. It is a contract between the engineer and the framework: what the engineer declares, and what the framework then owes them.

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

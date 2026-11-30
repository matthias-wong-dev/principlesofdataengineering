---
title: Towards a theory of data engineering
url: /theory/
label: Essay
lede: An understanding of the field that outlasts its technology.
description: What a theory of data engineering is, why the field needs one, and what one looks like.
---

## We lack a theory

Our field lacks an underpinning theory. We should be clear about what this means.

There are, for sure, time-tested methods: Codd's normalisation, Inmon's enterprise data warehouse, Kimball's dimensional modelling, Data Vault. But these are approaches within data engineering, ways of doing it. They are not a theory of the field itself.

Then there are frameworks and technologies: SQL, Spark, dbt, distributed systems. They carry real engineering knowledge, but the knowledge is bound to the technology that carries it.

And there are the elementary tutorials: the medallion architecture, the common patterns for staging and loading. They are often dismissed as 101. Yet they are the closest thing we have to a theory of data engineering, because they are the only material that tries to describe the work as a whole.

Further off, there is a body of deeply considered thought about information itself. William Kent's *Data and Reality* (1978) asked how far records can ever capture the things they describe. Yair Wand and Ron Weber gave an account, grounded in ontology, of what it means for an information system to represent the real world faithfully. Richard Wang and Diane Strong showed that, to the people who use data, quality means far more than accuracy.

This work is careful, and much of it anticipates what a theory of data engineering needs. But it was written by researchers, for researchers, about conceptual models and the systems that capture data. It seldom reaches the people who build pipelines, and it says little about the work they do: acquiring data, loading it, tracking its changes, recovering from failure, shaping it for use. It is a theory of information systems, not of data engineering.

All of these contain parts of a theory, especially within the scope of their approach. It would be absurd to say otherwise. But they do not amount to a theory of the discipline itself.

A theory of the discipline starts with its fundamentals: a few definitions of its primitives, its boundaries, its goals, and its relation to reality. From these, it derives principles for meeting those goals. The principles yield practices, and the practices are grounded in the real-world delivery of data engineering.

Done well, a theory does not overthrow or disregard what our predecessors and today's practitioners do. It honours the lessons they learned, absorbs them, and organises the field with a vocabulary that can be reused.

## Do we need a theory?

Yes, for three reasons.

### We cannot say what quality is

Without a theory, we have no language for our deeply held intuitions about better and worse work, other than "it is more efficient" or "it is more accurate".

Researchers said as much thirty years ago; Wang and Strong called their paper "Beyond accuracy". But the lesson never reached the practice. We know in our bones that this is not the whole story. "More efficient", "better optimised", even "more intuitive for the user" do not capture our full understanding of what makes a good data product.

### We are tossed about by every change in technology

Every time a new technology arrives, we seem to see the work anew, though the fundamentals have not changed. Without a theory, we struggle to carry old lessons to new platforms.

It should not be like this. Consider three statements.

> **Correspondence.** A primary key holds the relationship between a data record and business reality.

This is as true of a mainframe file as of a table in a lakehouse.

> **Proportionate change.** When little changes in business reality, little should change in the data pipeline.

This holds whether the pipeline is stored procedures, Spark jobs or dbt models. It is also a more useful demand than simply asking for "faster".

> **Fidelity of environments.** Development is a shadow of production.

This is true whatever the deployment tooling of the day.

Each is a statement about data engineering, not about a technology. Without a theory to hold them, we reinvent the same concepts on every technology we meet.

### We cannot teach the next generation

New engineers are bewildered when they approach the field. Again and again, we see them searching online for where to start, and finding that most recommendations are about SQL, Spark or Python. They cannot tell which of it will still matter in five years, or what lies underneath it all.

A field with a theory can hand it on. A field without one hands on its tools, and hopes the judgement follows.

## What does a theory of data engineering look like?

It begins with what data is.

> Data is a fragment of reality captured by process.

Data is neither reality itself nor mere record-keeping. It sits between the world and an organisation's understanding of the world. The data world is an imperfect projection of the business world: partial, shaped by the processes that captured it, and always slightly behind.

From this follows what data engineering is.

> Data engineering is an activity in which business intent is applied to data to create information—first for sight, then insight.

This sets the field's boundary and its goal. Data engineering does not end when data has been moved, cleaned or stored. It ends when the business can see itself through the data. Good data engineering establishes a correspondence between business reality and its representation in data, and sustains it as reality changes.

From the goal come principles. Each guards against an easy substitute: a way of appearing to do the work without doing it.

- Instead of garbage in, garbage out, add value through **expressive entities**.
- Instead of giant tables, create **meaningful fragments**.
- Instead of leaving users to guess, create **affordance**.
- Instead of stopping at what works now, **anticipate errors**.
- Instead of wholesale response, maintain **proportionate change**.
- Instead of waiting for clarity, **illuminate ambiguity**.
- Instead of stopping at the symptoms, find the **root cause**.

From the principles come practices, and this is where the existing methods return. They are not discarded; they are placed. Dimensional modelling becomes a craft of affordance, shaping data so that users can see what it offers. Staged, checked loads become a consequence of anticipating errors. Incremental loading becomes a consequence of proportionate change. Each method keeps what it learned, and gains a reason that does not depend on the method.

And from the practices comes delivery: the judgement a data engineer exercises when the business is ambiguous, the data is imperfect, and the easy substitute is always available.

This is the theory that [*Principles of Data Engineering*](/book/) sets out, starting from [What is data?](/docs/foundations/what-is-data/) It is a first attempt, and it will be wrong in places. But a theory that is wrong in places can be argued with and improved. A field without one can only be argued about.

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

And there are the elementary tutorials: the medallion architecture, the common patterns for staging and loading. They are often dismissed as 101. Yet they are the closest thing we have to a theory of data engineering, because they are the only material that tries to describe the work as a whole. Even the best-known attempt at the fundamentals, Reis and Housley's *Fundamentals of Data Engineering*, is organised around a lifecycle of activities: ingestion, transformation, storage, serving. It describes what the work does, not why.

Further off, there is a body of deeply considered thought about information itself. William Kent's *Data and Reality* (1978) asked how far records can ever capture the things they describe. Yair Wand and Ron Weber gave an account, grounded in ontology, of what it means for an information system to represent the real world faithfully. Richard Wang and Diane Strong showed that, to the people who use data, quality means far more than accuracy.

This work is careful, and much of it anticipates what a theory of data engineering needs. But it was written by researchers, for researchers, about conceptual models and the systems that capture data. It seldom reaches the people who build pipelines, and it says little about the work they do: acquiring data, loading it, tracking its changes, recovering from failure, shaping it for use. It is a theory of information systems, not of data engineering.

All of these contain parts of a theory, especially within the scope of their approach. It would be absurd to say otherwise. But they do not amount to a theory of the discipline itself.

A theory of the discipline starts with its fundamentals: a few definitions of its primitives, its boundaries, its goals, and its relation to reality. From these, it derives principles for meeting those goals. The principles yield practices, and the practices are grounded in the real-world delivery of data engineering.

Done well, a theory does not overthrow or disregard what our predecessors and today's practitioners do. It honours the lessons they learned, absorbs them, and organises the field with a vocabulary that can be reused.

Technology tells us what we can do. Methods tell us how to do it. A theory tells us what we ought to do.

## Do we need a theory?

Yes, for three reasons.

### We cannot say what quality is

Without a theory, we have no language for our deeply held intuitions about better and worse work, other than "it is more efficient" or "it is more accurate".

Researchers said as much thirty years ago; Wang and Strong called their paper "Beyond accuracy". But the lesson reached data governance more than it reached the people who build pipelines. We know in our bones that this is not the whole story. "More efficient", "better optimised", even "more intuitive for the user" do not capture our full understanding of what makes a good data product.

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

From the goal come principles: expressive entities, meaningful fragments, affordance, anticipating errors, proportionate change, illuminating ambiguity, finding the root cause. From the principles come practices, and this is where the existing methods return. They are not discarded; they are placed, and each gains a reason that does not depend on the method.

But a theory does not earn its place by being elegant. It has to prove itself by solving real problems, the kind a data engineer meets on an ordinary working day, better than the field can solve them without it.

## Testing the theory

[*Principles of Data Engineering*](/book/) lays out the theory from its first definition to its practices. Here are three examples drawn from the book. The first is about modelling: establishing a correspondence with reality. The second is about pipelines: sustaining it. The third is about aim: why we are doing this in the first place.

### Modelling: counting inspections

A junior developer writes a measure, `[Inspection count]`, as a distinct count of `[Inspection ID]`. Each `[Inspection ID]` is the record an inspector creates when they enter a car inspection into the quality system.

It runs. It returns a number. It may even match last month's report. So how do you tell them it is wrong?

With the theory, you can simply talk it through:

"What are you actually counting here? Not inspections. You're counting the rows the system happens to write when an inspector records one. Today that's one row per car. But suppose the vendor changes the backend tomorrow, and every inspection is saved as two rows. Your measure doubles overnight. Did the inspectors work twice as hard?

"So before you count `[Inspection ID]`, find out how it gets created. Talk to someone who uses the system. Is it one per car, or one per save, or one per screen? Could that change in the next upgrade?

"Better still, count something that exists outside the system: the number of cars inspected, the hours spent, the number of inspectors. The system can change however it likes, and an hour is still an hour."

That conversation follows directly from the first definition:

> Data is a fragment of reality captured by process.

`[Inspection ID]` is a fragment shaped more by the process than by the reality. Without the theory, all you can hand the developer is a rule of thumb, "don't count keys", and no way to tell when it applies. With it, they can reason the next case out for themselves. The book develops this in [Designing measures](/docs/presenting-insights/designing-measures/#alignment-to-business-reality).

### Pipelines: unstable columns

A junior developer brings a source system's `[Update datetime]` column into a table. It is there in the source, it looks useful, and it costs nothing to carry.

How do you explain that it is possibly a bad idea?

"Not all update datetime columns are created equal. Some are system columns. A single change to the source database, an upgrade or a migration, can touch every row, and suddenly millions of rows churn for no reason.

"More importantly, you send the wrong signal downstream. Every table that reads yours sees millions of changes. Reports refresh, history fills up, and the machine learning predictions re-fire, all because a column changed that means nothing to the business.

"You are responsible for making sure that changes in your pipeline reflect changes in real-world information. The real world rarely updates millions of rows at once. And when it does, for a real reason, you need to know."

Without a theory, we can only grasp at intuitions for when a column like this is or isn't appropriate. With one, it follows straight from the definition:

> Data is a fragment of reality captured by process.

To judge the column, the developer has to know all four: the data, the reality, the capture and the process. The book develops this as [proportionate change](/docs/quality-reliability/fault-tolerance/#stability): ordinary changes should produce ordinary effects.

### Aim: dashboards nobody uses

The discipline often struggles to articulate its value, and nowhere is this clearer than in our love–hate relationship with dashboards.

Practitioners seem to hate them: the dashboard swamp, report after report that nobody opens. Yet the business keeps asking for more. The responses range from despair at a business that does not know what it wants and is distracted by flashy reports, to calls for "actionable impact".

I believe the answer is simpler. It lies in a mismatch between what we expect data engineering to do and what it is actually doing.

As the opening essay, [Unglamorous data](/docs/foundations/unglamorous-data/), explains, there is a difference between sight, the ability to see anything at all, and insight, the ability to see interesting things. You need sight before you can have insight. But sight is worthwhile in itself.

People build dashboards expecting insight. Most of the time, what the business gets is sight: visibility over what is happening. The first time, for most of the business, that is genuinely insightful. Later, sight becomes ordinary. But visibility is no less important for being ordinary. That it is neglected once people are used to it does not invalidate its value; it situates it.

This is not a defence of bad dashboards. It is a defence of the value of visibility, and a warning not to confuse it with insight.

It follows straight from the definition. If data is a fragment of reality, and data engineering is the craft of representing business reality, then the first thing it delivers is the ability to see. So the chapter [What is data engineering?](/docs/foundations/what-is-data-engineering/) says:

> The aim of data engineering is first sight, then insight.

## A first attempt

This is my attempt at articulating a theory for the field.

My motivation is not to be first, or to win some hypothetical contest of intellectual history. It is to be helpful, and to advance the discipline: to absorb what I have seen work, and to pass it on.

Data engineering matters more now than it ever has. In the age of AI, institutions, businesses and governments will base critical decisions on pipelines buried deep inside their systems. Those pipelines cannot afford to be fragile, misleading or wasteful. Above all, they cannot pass their complexity on to their users and abandon them to guessing.

This is a first attempt, and it will be wrong in places. I would rather it were argued with than ignored. A theory that is wrong in places can be corrected. A field without one can only go on guessing.

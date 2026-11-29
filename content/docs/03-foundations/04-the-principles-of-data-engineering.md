---
title: The principles of data engineering
url: /docs/foundations/the-principles-of-data-engineering/
aliases:
  - /docs/judgement-under-ambiguity/the-six-principles-of-data-engineering/
description: "Introduces the principles of data engineering as disciplines for resisting shallow curation and exercising judgement under ambiguity."
lede: The epitome of data engineering is judgement under ambiguity.
weight: 5
# draft: true
---

## Judgement under ambiguity

In the chapter [What is data engineering?](/docs/foundations/what-is-data-engineering/), we began with the aim of data engineering, its task, and its challenges.

The aim of data engineering is first sight, then insight.

The task is to reshape data in light of intent.

The challenge is the fluid nature of data engineering:

- Easy substitutes—business areas have access to quick alternatives to insight that avoid the hard work of data engineering.
- Open-endedness—business areas may pursue new or different questions as they see more data.
- Ambiguity of aim—business areas may not be clear about how they want to use data, or different areas may have different aims.

But throughout this book, we will see that the business is not the problem.

> The data engineer’s greatest enemy is not the stakeholder asking for shortcuts, but the engineer’s own willingness to provide them.

The business will often ask for the fastest and easiest outcome. This is to be expected. It is the data engineer who must decide how to respond.

Many data engineers, new or experienced, respond through the enemy of data engineering: [shallow curation](/docs/foundations/what-is-data-engineering/#the-enemy-of-data-engineering)—taking the source data, carefully preserving all the information as-is, and presenting it to users under new names and visualisations.

Through shallow curation, a data engineer can reproduce source data in a cleaner environment, build reporting tables, refresh dashboards, and fix visible errors while still avoiding the deeper work.

The result may look technically correct. It may even be appreciated. But it remains a substitute for real data engineering.

Real data engineering refuses easy answers that simplify the genuine complexity of business and data reality. It requires accepting, and operating within, the fluid nature of data engineering.

This means the mark of the best data engineer is **sustained judgement under ambiguity**.

## The principles

The principles of data engineering can be seen in this light:

- Instead of garbage-in-garbage-out with raw data, add value through **expressive entities**.
- Instead of building giant tables, create **meaningful fragments**.
- Instead of leaving users to guess, create **affordance**.
- Instead of stopping with what works now, **anticipate errors** that may occur.
- Instead of wholesale response, maintain **proportionate change**.
- Instead of waiting for clarity, **illuminate ambiguity**.
- Instead of stopping at the symptoms, diagnose the **root cause**.

Instead of applying quick fixes to what is visibly wrong, the expert data engineer asks what must be right for business intent—now and into the future.

The principles are disciplines that guard against the temptation of easy substitutes. They help the data engineer keep working until data has been shaped into information that can serve business intent.

It is not a matter of fast workaround versus slow and proper. It is the difference between what gets tangled up in a mess and what remains usable under change.

## The rest of the book

Each part of the book develops the principles in turn:

- [Creating information](/docs/creating-information/) develops **expressive entities** and **meaningful fragments**.
- [Presenting insights](/docs/presenting-insights/) develops **affordance**. Information does not become insight until users can see it, touch it, and ask it questions.
- [Quality & reliability](/docs/quality-reliability/) develops **anticipate errors**.
- [Efficient & stable pipeline](/docs/efficient-stable-pipeline/) develops **proportionate change**.
- [Judgement under ambiguity](/docs/judgement-under-ambiguity/) develops **illuminate ambiguity** and diagnose the **root cause**.

The book closes with the essay [Hallmarks of quality](/docs/judgement-under-ambiguity/closing-essay-hallmarks-of-quality/). This essay was written years before this text and is reproduced with minimal edits. It guided the years of work that preceded this book. Although it is written in a different register and uses different terms, it can be read as a summary of the book.

> [!NOTE]
> **Key ideas**
>
> The epitome of data engineering is judgement under ambiguity.
>
> The data engineer’s greatest enemy is not the stakeholder asking for shortcuts, but the engineer’s own willingness to provide them.
>
> Shallow curation, the enemy of data engineering, reproduces source data in a cleaner environment, applies stated requirements, and produces reporting tables without doing the deeper work of shaping data toward business intent.
>
> The principles guard against the temptation of easy substitutes.
>
> The principles are **expressive entities**, **meaningful fragments**, **affordance**, **anticipate errors**, **proportionate change**, **illuminate ambiguity**, and **root cause**.
>
> These principles help the data engineer keep working until data has been shaped into information that can serve business intent.

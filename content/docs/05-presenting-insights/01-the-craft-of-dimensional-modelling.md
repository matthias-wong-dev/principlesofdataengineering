---
title: The craft of dimensional modelling
url: /docs/presenting-insights/the-craft-of-dimensional-modelling/
description: Dimensional modelling through a semantic model, why it matters more with AI agents, and why a Power BI model is best understood as a product.
lede: Information does not become insight until users can see it, touch it, and ask it questions.
weight: 2
---

## From information to insight

The previous section, [Creating information](/docs/creating-information/expressiveness-and-fragment-modelling/), built reusable blocks of information from data. The next question is how to assemble that information into a product that business users can explore, understand, and trust.

One method has remained central: **dimensional modelling through a semantic model**.

A semantic model is one in which the business meaning of data has been resolved and organised for use, with its tables, relationships, measures, names, and descriptions arranged around the questions users ask. A dimensional model is one approach to semantic modelling. It organises information into facts, which users measure, and dimensions, which users touch to filter, group, and compare.

This has only become more important with the rise of AI agents. Semantic models are now the source of resolved meaning in an organisation, and AI agents, acting on behalf of users, retrieve answers from them without the user ever seeing a table.

Many products expose a semantic model to users. Power BI is especially important because it offers a free range of filtering and interaction. A data engineer needs to anticipate how users click, drag, and drop, and how the model responds.

> A dimensional model in Power BI is therefore best understood as a product.

## The craft

Building a data pipeline is largely an engineering exercise. It requires correctness, reproducibility, performance, and maintainability.

Building a dimensional model also requires those things. But the work becomes much easier when the upstream tables are ready for assembly: meaningful fragments become facts; expressive reference tables become dimensions; binary flags simplify measures. The technical work of dimensional modelling is greatly simplified when it is built on a strong foundation.

The central difficulty of dimensional modelling lies elsewhere.

When building a pipeline, the data engineer is mainly concerned with informational value: how data can be transformed into faithful, reusable, business-relevant information. When building a dimensional model, the data engineer must also anticipate how users will think, ask, filter, drill, and otherwise use the model.

The model must not only be correct. It must feel natural to use and intuitively aligned to business intent, without needing a manual to be used.

This is why dimensional modelling is a craft, and why it requires the principle of [affordance](/docs/presenting-insights/affordance/).

In practice, this craft appears in modelling decisions, many of which are not questions of correctness alone: which tables should be visible, which columns should be hidden, which measures should be defined, which relationships should be active, and how the model should guide the user’s attention.

The hard question is therefore not only: "How do I build the dimensional model?"

It is also:

> How should the dimensional model behave to anticipate user needs?

Three guiding questions organise the chapters in this section:

- What does a good dimensional model look and feel like?
- What modelling tools are available to anticipate a range of user behaviours?
- How do we know what the user will do with the model?

---
title: The craft of dimensional modelling
url: /docs/presenting-insights/the-craft-of-dimensional-modelling/
description: Dimensional modelling through a semantic model, why it matters more with AI agents, and why a Power BI model is best understood as a product.
lede: Information does not become insight until users can see it, touch it, and ask it questions.
weight: 2
---

## From information to insight

Insight is information analysed in light of intent. The previous section, [Creating information](/docs/creating-information/expressiveness-and-fragment-modelling/), focused on building reusable blocks of information from data.

This section, **Presenting insights**, asks the next question.

How should that information be assembled into a product that business users can explore, understand, and trust?

Modern data engineers may present insights in a variety of ways. Yet one method has remained central: **dimensional modelling through a semantic model**.

A semantic model is one in which the business meaning of data has been resolved and organised for use, with its tables, relationships, measures, names, and descriptions arranged around the questions users ask. A dimensional model is one approach to semantic modelling. It organises information into facts, which users measure, and dimensions, which users touch to filter, group, and compare.

This has only become more important with the rise of AI agents. Through AI agents, semantic models are now the source of resolved meaning and the means by which data is provided to the organisation. AI agents, acting on behalf of users, retrieve answers from the semantic model without the user ever seeing a table.

There are many types of products that expose a semantic model to users, but one is especially important—Power BI.

Power BI semantic models are especially important because they provide a free range of filtering and interaction possibilities. A data engineer needs to anticipate how users click, drag and drop, and how the model responds.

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

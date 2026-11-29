---
title: The craft of dimensional modelling
url: /docs/presenting-insights/the-craft-of-dimensional-modelling/
description: Dimensional modelling as a product interface, for people and AI agents alike, and why it remains central with the rise of AI.
lede: Information does not become insight until users can see it, touch it, and ask it questions.
weight: 2
---

## From information to insight

The previous section, [Creating information](/docs/creating-information/expressiveness-and-fragment-modelling/), focused on building reusable blocks of information from data. This section, **Presenting insights**, asks the next question.

How should that information be assembled into a product that users can explore, understand, and trust?

Data engineers may present information in a variety of ways. Yet one method has remained central: **dimensional modelling**. It is the traditional way of presenting information to people. Facts are what users measure; dimensions are how they slice, filter, and compare.

Today, dimensional models usually live in a semantic model, the layer through which business users query data. Power BI is one example.

With the rise of AI, that layer has a new kind of user. Business users increasingly ask their questions in natural language, and AI agents read the semantic model to answer them.

AI has not replaced the need for dimensional modelling. A data engineer building a model for AI still faces the same question. How should the model behave so that it is used correctly? An AI agent that meets an ambiguous name, or two routes to the same number, guesses, just as a person would.

> A dimensional model is therefore best understood as a product interface, for people and AI agents alike.

## The craft

Building a data pipeline is largely an engineering exercise. It requires correctness, reproducibility, performance, and maintainability.

Building a dimensional model also requires those things. But the work becomes much easier when the upstream tables are ready for assembly: meaningful fragments become facts; expressive reference tables become dimensions; binary flags simplify measures. The technical work of dimensional modelling is greatly simplified when it is built on a strong foundation.

The central difficulty of dimensional modelling lies elsewhere.

When building a pipeline, the data engineer is mainly concerned with informational value: how data can be transformed into faithful, reusable, business-relevant information. When building a dimensional model, the data engineer must also anticipate how users will think, ask, filter, drill, and otherwise use the model.

The model must not only be correct. It must feel natural to use and intuitively aligned to business intent.

A dimensional model should not need a manual to be used. That is the principle of [affordance](/docs/presenting-insights/affordance/).

This is why dimensional modelling is a craft.

In practice, this craft appears in modelling decisions, many of which are not questions of correctness alone: which tables should be visible, which columns should be hidden, which measures should be defined, which relationships should be active, and how the model should guide the user’s attention.

The hard question is therefore not only: "How do I build the dimensional model?"

It is also:

> How should the dimensional model behave to anticipate user needs?

Three guiding questions organise the chapters in this section:

- What does a good dimensional model look and feel like?
- What modelling tools are available to anticipate a range of user behaviours?
- How do we know what the user will do with the model?

---
title: A Guide to Enterprise Data Engineering
bookCollapseSection: false
bookToC: false
---

## Business reality made visible

**Principles of Data Engineering** is a guide to building data representations that make business reality visible.

Most data engineering books teach pipelines, platforms, and tools. This book is about something more fundamental: turning fragments of reality into reliable information that organisations can use to understand, decide, and act.

The recurring theme of the book is:

> Data engineering is the process of applying business intent to data to create information—first for sight, then for insight.

It is underpinned by a central premise:

> Data is a fragment of reality.

That's why data engineering is not about moving records from point A to point B. It is to make reality legible to business.

The book is organised around [six principles](../docs/judgement-under-ambiguity/the-six-principles-of-data-engineering/):

1. **Expressive entities**
2. **Meaningful fragments**
3. **Anticipate errors**
4. **Proportionate change**
5. **Illuminate ambiguity**
6. **Diagnose root causes**

Data representations that make reality visible. Data representations that survive real systems. Data representations that stop organisations from guessing.

## Read the opening essay

> Glamorous data is the ability to *see interesting things*, while unglamorous data is the ability to *see anything at all.*

<p class="pd-cta"><a class="pd-button pd-button-solid" href="/docs/foundations/unglamorous-data/">Read Unglamorous data →</a></p>

## Download the book

<ul>
  <li><a href="/downloads/Principles%20of%20Data%20Engineering.pdf" download="Principles of Data Engineering.pdf">Download the PDF</a></li>
  <li><a href="/downloads/Principles%20of%20Data%20Engineering.epub" download="Principles of Data Engineering.epub">Download the ePub</a></li>
</ul>

## Use the book with AI agents

This book is available as agent skills, for example for Claude Code.

Increasingly, data engineering work is being done by AI. Does that mean data engineers are obsolete?

On the contrary. The principles of this book show why human guidance is critical to making AI agents effective. The chapter [Steering AI agents](../docs/judgement-under-ambiguity/steering-ai-agents/) shows how the modern data engineer can steer AI agents by understanding and applying the principles of this book.

<ul>
  <li><a href="/downloads/data-engineering-skill.zip" download="data-engineering-skill.zip">Download the skill</a></li>
</ul>

## Applied to Microsoft Fabric

The principles are technology-agnostic. This book applies them to Microsoft Fabric.

Many of the book's core patterns need to be automated: [automated testing](../docs/quality-reliability/tests-and-assumptions/), [stage-and-merge loading](../docs/efficient-stable-pipeline/load-mechanics/), [fault tolerance](../docs/quality-reliability/fault-tolerance/), [incremental bookmarks](../docs/efficient-stable-pipeline/tracking-changes/), [dynamic measure selectors](../docs/presenting-insights/measure-of-measures/), [metadata as data](../docs/quality-reliability/quality-metadata/), and [dependency-aware load orchestration](../docs/efficient-stable-pipeline/load-orchestration/). These are fundamental, and data engineers should not have to hand-roll them on every project.

That's why they are implemented in [Weaver](https://weaverstack.dev), an open-source framework that runs entirely on Microsoft Fabric. All you need is `pip install`.

- **Full parity between Lakehouses and Warehouses:** Python, Spark SQL and T-SQL load tables and files to one contract.
- **A single DAG across Fabric:** Lakehouses, Warehouses, semantic models and reports, built, loaded and tested in order.
- **Enterprise Power BI:** automated DAX tests, TMDL modelling conventions, and reports deployed to different sources.
- **Production-grade CI/CD:** swap deployment targets with a config file, with no code change.
- **Live observability:** a DirectLake report of estate health, lineage, bus matrices and load performance.
- **Built for AI agents:** a Python API and CLI with structured JSON output.

Moreover, a table is a table, whether it is loaded by SQL or by Python. Robust data engineering should not be limited to SQL transforms. Engineers loading files and tables in Python need the same guarantees.

<p class="pd-cta"><a class="pd-button pd-button-solid" href="https://weaverstack.dev/">Explore Weaver →</a></p>

## Demonstrated on I <span class="heart" style="color:#c9162f" aria-label="love">♥</span> Gov

The principles in this book are demonstrated through [I <span class="heart" style="color:#c9162f" aria-label="love">♥</span> Gov](https://ilovegov.datawithoutguessing.com).

If anything is fragmented and hard to understand, it is government. That's why government is one of the best places to show how data can make business reality visible.

I <span class="heart" style="color:#c9162f" aria-label="love">♥</span> Gov brings public data from every department into one connected view of government, including the budget, who government hires, what it pays others to provide, who it funds, and who it directly supports. It refreshes every night.

From making government easy to understand through expressive entities, to dealing with breaking changes in government sources, I <span class="heart" style="color:#c9162f" aria-label="love">♥</span> Gov demonstrates every principle in this book.

It, too, is built on Weaver, using the same AI agent skills published with this book.

<p class="pd-cta"><a class="pd-button pd-button-solid" href="https://ilovegov.datawithoutguessing.com/">Visit I <span class="pd-heart" aria-hidden="true">♥</span><span class="pd-visually-hidden">love</span> Gov →</a></p>

## Some ideas inside

- [What is data, really?](../docs/foundations/what-is-data/)
- [A fundamental difference between mutable and immutable entities](../docs/creating-information/mapping-the-data-world/)
- [Three steps to modelling any system](../docs/creating-information/entity-processing/)
- [Multiple timelines while staying sane](../docs/creating-information/entity-tracking/)
- [Powerful storytelling techniques that make sense for your business](../docs/creating-information/storytelling/)
- [Building a data product that can answer any question](../docs/presenting-insights/anticipating-questions/)
- [Treating dimensional modelling like UX, and not static reports like it is the 90s](../docs/presenting-insights/dimensional-modelling-for-ux/)
- [A row-level security pattern that is simple enough to implement but sophisticated enough to handle anything](../docs/presenting-insights/interactive-row-level-security/)
- [Metadata that is not compliance theatre](../docs/quality-reliability/quality-metadata/)
- [How not to get into a mess with incremental load and messy times](../docs/efficient-stable-pipeline/tracking-changes/)
- [Parallel load orchestration that does not cost you a cent](../docs/efficient-stable-pipeline/load-orchestration/)
- [Why stakeholder confusion is not a defect](../docs/judgement-under-ambiguity/working-with-stakeholders/)
- [Why you cannot rely on the project manager](../docs/judgement-under-ambiguity/construction-planning/)
- [Four steps out of any disaster scenario](../docs/judgement-under-ambiguity/when-things-go-wrong/)
- [A manifesto for your team](../docs/judgement-under-ambiguity/closing-essay-hallmarks-of-quality/)

## Data Without Guessing

This book is provided as part of [Data Without Guessing](https://datawithoutguessing.com).

Comments and questions are welcome: contact [matthias@datawithoutguessing.com](mailto:matthias@datawithoutguessing.com).

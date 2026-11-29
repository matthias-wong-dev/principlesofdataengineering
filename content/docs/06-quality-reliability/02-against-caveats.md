---
title: Against caveats
url: /docs/quality-reliability/against-caveats/
description: Why data quality cannot be addressed through caveats. Useless with caveats is still useless.
lede: Why data quality cannot be addressed through caveats.
weight: 2
---

Caveats have become normalised.

Open almost any dashboard or data product today and you will find them. The wording changes, but the idea is always similar: *do not compare this with that; this excludes something else; these figures come from a different source; this data is only published quarterly.* Each caveat is usually correct. Each faithfully describes a limitation of the underlying data.

Here's the problem though.

> **Useless with caveats is still useless**

The consumer is still expected to understand publication schedules, incompatible definitions or missing data before they can understand the chart in front of them. The engineering challenge has simply been transferred from the producer to the reader.

At some point a product becomes technically correct while practically unusable.

> **Every caveat preserves complexity rather than removing it.**

## Building I ♥ Gov {#building-i-love-gov}

This became particularly apparent while building *I <span class="pd-heart" aria-hidden="true">♥</span><span class="pd-visually-hidden">love</span> Gov*.

Government publishes an extraordinary amount of information, but it does not publish a single view of government. Instead, each department, agency and reporting process publishes data independently, according to its own purpose, timetable and definitions. Some datasets are updated daily, others monthly, quarterly or annually. Some report expenses while others report cash. Some are revised months after publication, while others are never revised at all. None of these differences is unreasonable. Each publication has been designed to satisfy a particular purpose.

The difficulty compounds when those publications are brought together.

One possible approach would have been to preserve every difference exactly as it appeared in the source material. Every page could explain why one figure was an estimate while another was an actual, why two totals did not reconcile, or why one chart extended three months beyond another. The website would have been accompanied by an ever-growing collection of explanatory notes.

None of those explanations would have been wrong.

They also would not have solved the problem.

The purpose of *I <span class="pd-heart" aria-hidden="true">♥</span><span class="pd-visually-hidden">love</span> Gov* is to create a plain language window into government that the public can understand. Creating a wall of caveats would have defeated the purpose.

> **Every source tells its own story. The data product tells one story for the reader.**

Caveats would not have helped with that.

## Rethinking data quality

Where the industry has gone astray is to think of data quality from the perspective of accuracy rather than purpose.

Accuracy is important, but it is only one dimension of quality. A dataset may be perfectly accurate and yet still be unsuitable for the decision it is intended to support.

> **Perfectly accurate data can still be unfit for purpose.**

This is why I prefer to think about quality in terms of *fitness for intent*. The question is not simply whether the data is correct. The question is whether it enables the consumer to achieve the purpose for which the product exists.

Thinking this way changes how we engineer data products. Rather than preserving every local difference between publications, we decide which differences matter to the story being told and which should be absorbed into the engineering itself.

A good example is the *I <span class="pd-heart" aria-hidden="true">♥</span><span class="pd-visually-hidden">love</span> Gov* [Gov fast facts](https://ilovegov.datawithoutguessing.com/au/gov-fast-facts/). It draws on Commonwealth finances, AusTender procurement, APS Gazette vacancies and GrantConnect funding. Each source is published on a different timetable, with different reporting periods and different delays. Financial data may be monthly or annual, procurement and grant records are updated as transactions are published, and APS vacancies arrive continuously.

The simplest implementation would have been to display the latest available value for each program and accompany every chart with an explanation of why one series stopped in April, another in March, another in December, and another a year earlier. Technically, that would have been accurate.

Instead, every time series advances together at the beginning of each month. Where data has not yet been published, the chart simply shows that the series is one, two or three months behind. The reader immediately understands both the latest position and the freshness of the data, without first having to understand the publication schedule of every government program.

The publication schedules have not become any simpler. The product has simply absorbed that complexity on behalf of the reader.

This distinction is explored further in [Data quality](/docs/quality-reliability/three-approaches-to-data-quality/), where I discuss why quality should be measured against business intent rather than accuracy alone.

## The purpose of data engineering

Ultimately, caveats are sometimes necessary. No data product can completely eliminate uncertainty, and pretending otherwise would be misleading.

The question is where that uncertainty should be managed.

Should it remain visible to every consumer, forcing each person to reconstruct the picture for themselves? Or should it be addressed once, through thoughtful engineering, so that thousands of consumers can benefit from a simpler and more coherent product?

To me, that is one of the defining responsibilities of data engineering.

> **The purpose of data engineering isn't to explain complexity. It's to remove it.**

*First published on 30 July 2026 at [Data Without Guessing](https://datawithoutguessing.com/articles/).*

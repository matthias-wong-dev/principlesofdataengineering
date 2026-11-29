---
title: CI/CD
url: /docs/quality-reliability/ci-cd/
description: Why CI/CD in data differs from software. Code moves from development to production, but information accumulates in production, so production is the real thing and development is its shadow.
lede: Dev is a shadow of prod.
weight: 6
---

## Code moves, information accumulates

In software, continuous integration and continuous deployment (CI/CD) move code from development to production. The code is written in development, tested, and promoted. Production is the latest place the code has reached.

If a production server is lost, it can be rebuilt from the code. Nothing of value lives only in production.

Data is different. The code still moves from development to production. But production also holds something that cannot be rebuilt from code: the information that has accumulated there.

Consider what production holds after a year of running:

- snapshots taken at the end of each period, which [entity tracking](/docs/creating-information/entity-tracking/) depends on;
- the history of changes [tracked](/docs/efficient-stable-pipeline/tracking-changes/) from source systems, many of which keep only the current state;
- files and extracts that the source no longer holds;
- reports and decisions that people have already made on the data.

None of this is in the repository. Rerunning the code in a fresh environment does not bring it back.

> In software, code moves from development to production. In data, information accumulates in production.

## Prod is the real thing

This changes the mental model of environments.

A common question is how data should get into production. If legacy data is being migrated, should it not be pulled into development first, tested, and then promoted?

Operationally, the instinct is correct. Changes should be developed and tested before they reach production. But the mental model is wrong.

> Prod is the real thing. Dev is a shadow of prod.

Development is best thought of as "prod plus some changes you want to make". The migration code is written and tested in development, against data that resembles production. The migrated data lands in production. It is not built in development and then carried across.

This mental model holds up as situations become more complex. When a change goes wrong, the question is never how to restore development. It is what has happened to the real thing.

## Start with prod

This may be controversial. But when starting from scratch, it is often better to build directly in what will become production, without worrying too much about development initially.

A new data product usually has one or two people working on it. There is little to break and few people relying on it. Use that opportunity to establish the real end-to-end flow, from source to report, and get the basic structure of the architecture working.

Once the system stabilises, becomes more complex, or becomes something people rely heavily on, establish a separate development environment and a proper development rhythm. At that point, Git discipline is just as important as workspace discipline.

## Environments as needed

In a mature engineering environment, there are typically around five environments. In Microsoft Fabric, each is usually a workspace.

| Environment | Purpose |
|---|---|
| Dev | The playground. Build, experiment, break things, and fix them without affecting anyone else. |
| UAT | Users test the proposed changes and confirm they meet their needs. |
| Integration | Code from different teams is brought together and checked for compatibility. It may have little or no data. It is the equivalent of a Git merge, but for deployed objects. |
| Preprod | An environment that closely resembles production, where complete runs are rehearsed before release. |
| Prod | The real system that users and downstream processes depend on. |

Not all five are needed from day one. Each is added as stronger controls, collaboration, and assurance are needed.

But the mental model does not change as environments are added. Prod is the real system. The other environments exist to help change it safely.

## Train like you fight

If production is the real thing, then the other environments are where the data engineer trains for it.

> Train like you fight.

A deployment that has only been tried in development has not been rehearsed. Development has a fraction of the data, none of the history, and none of the timing of production. A change that runs in minutes against development data may run for hours against a year of accumulated history. A schema change that is harmless on an empty table may break a table that has been tracking changes for months.

This is the purpose of preprod. It resembles production as closely as possible: the same objects, the same orchestration, a realistic volume of data, and the same order of loads. Complete runs are rehearsed there, and the data engineer observes how everything behaves together before release.

Training like you fight also applies to the deployment itself. Changes should reach production the same way every time, through the same pipeline, so that the deployment is rehearsed as often as the code. A deployment done by hand, differently each time, cannot be rehearsed.

Finally, the fight is not over when the deployment succeeds. As in [when things go wrong](/docs/judgement-under-ambiguity/when-things-go-wrong/), the data engineer checks the final effect in production: not whether the code ran, but whether the outputs are correct.

## Anticipate errors

Every deployment is a predictable moment of breakage. It is the moment when code that has never met production meets it.

CI/CD is therefore an extension of the principle **anticipate errors**. The data engineer does not assume that a change which worked in development will work in production, but rehearses it under conditions that resemble production as closely as possible.

> [!NOTE]
> **Key ideas**
>
> In software, code moves from development to production. In data, information accumulates in production.
>
> Production holds what cannot be rebuilt from code: snapshots, tracked history, extracts the source no longer holds, and decisions already made.
>
> Prod is the real thing. Dev is a shadow of prod, "prod plus some changes you want to make".
>
> When starting from scratch, build in what will become production, and add environments as the system stabilises and people rely on it.
>
> Environments are added as stronger controls, collaboration, and assurance are needed. They exist to help change production safely.
>
> Train like you fight. Rehearse complete runs, and the deployment itself, under conditions that resemble production.
>
> CI/CD is an extension of the principle **anticipate errors**.

---
title: Tests and assumptions
nav_title: Tests and assumptions
url: /contract/tests/
weight: 4
label: Contract · Sheet 4
lede: The declaration and guarantees for the checks that make failure visible.
description: The data engineering contract for tests and assumptions. The declaration headers, and what a conforming framework must guarantee when it runs, compares and records them.
---

A test checks the logic that was written: it compares an expected result with an actual one, and passes when they agree. An assumption checks the world the logic depends on: it returns the rows that contradict something believed about the data, and passes when it returns no rows. Both are written as authored logic, in any language. The framework is responsible for running them, comparing and recording their results, and keeping those results current.

## Syntax

```text
Test ID: qualified_name
Description: text
[ Primary key: column_list ]
[ Dependencies: { [] |
    - qualified_name
    [ ...n ] } ]
[ Notes: text ]
```

```text
Assumption ID: qualified_name
Description: text
[ Dependencies: { [] |
    - qualified_name
    [ ...n ] } ]
[ Notes: text ]
```

The conventions are those of the [Tables](/contract/tables/#syntax) syntax.

## Examples

`Cake.SalesValueReconciles` checks that conforming the two ordering systems into [`Cake.Sales`](/contract/tables/#examples) neither lost nor invented any sales value. The expected side totals each system's own sales table; the actual side totals `Cake.Sales`. The primary key attributes any difference to the system it came from.

```yaml
Test ID: Cake.SalesValueReconciles

Description: The total value of sales in Cake.Sales, for each source system, equals the total in that system's own sales table.

Primary key: Source system
```

`Cake.StatusMapped` checks a belief the conforming logic relies on: that every status either system uses has a conformed meaning. A system that introduces a new status breaks it without any change to the code.

```yaml
Assumption ID: Cake.StatusMapped

Description: Every status code in either ordering system maps to a conformed status in Cake.StatusMap. A code with no mapping is returned, with the system it came from.
```

## Keys

| Key | Applies to | Required | Meaning |
|---|---|---|---|
| `Test ID` | Test | Yes | The test's identity: a name unique within the project, normally `Schema.Object`. It must agree with the file's name and location. |
| `Assumption ID` | Assumption | Yes | The assumption's identity: a name unique within the project, normally `Schema.Object`. It must agree with the file's name and location. |
| `Description` | Both | Yes | What the check asserts, in business terms. |
| `Primary key` | Test | No | Columns that pair expected and actual rows for the same entity, so that each difference is attributed to it. It does not change whether the test passes. |
| `Dependencies` | Both | No | The objects the check reads. Inferred from the logic; a declared list replaces inference. A check cannot itself be a dependency. |
| `Notes` | Both | No | Free text. |

A header declares exactly one of `Test ID` and `Assumption ID`. Tests and assumptions share one namespace.

## Remarks

### The header

A test or assumption is declared by a header under the same rules as a [table](/contract/tables/#the-header): one YAML mapping at the start of the file that holds its logic. Only the header is part of the contract.

### What the logic returns

| Check | The logic returns | Passes when |
|---|---|---|
| Test | Two results, expected and actual, with the same columns in the same order. | The two agree in both directions. |
| Assumption | The rows that contradict what is believed. | No rows are returned. |

The framework, not the engineer, compares expected and actual ([V1](#evaluate)).

### Tests and assumptions

A failed test indicates an error in the logic. A failed assumption indicates that the data no longer matches what the logic assumes; the logic may still be correct. The two are recorded as different kinds ([V6](#record)).

## Guarantees

A conforming framework provides every guarantee below, in every language it supports.

### Evaluate

**V1. Comparison.** For a test, the framework must compare expected and actual in both directions: rows expected but missing from the actual result, and rows in the actual result that were not expected. The test passes only when both are empty.

**V2. Shape.** Expected and actual must have the same columns in the same order. A mismatch is an error in the test, not a failed result.

**V3. Correlation.** Where a test declares a primary key, the framework must pair expected and actual rows by that key, so that each difference is reported against its entity. Key values must be present and unique on each side. The key must not change whether the test passes.

**V4. Violations.** For an assumption, every returned row is a violation. The assumption passes only when it returns no rows.

### Record

**V5. Outcomes.** Every run of a check must have one of three outcomes: passed, failed, or invalid. A check that could not be evaluated is invalid. It must never be reported as passed, or as a failure in the data.

**V6. Results.** Every run must be recorded, with its outcome, its time, and its counts: rows missing and unexpected for a test, violations for an assumption. Tests and assumptions are recorded as different kinds. The current result of each check must be queryable in the same catalogue as the objects it reads, and earlier results kept as history.

**V7. Diagnosis.** The framework should make the differing or violating rows available to whoever investigates a failure.

### Keep current

**V8. Dependencies.** Dependencies are inferred or declared as for [tables](/contract/pipelines/#dependencies), and recorded in the same graph.

**V9. Currency.** A passed result must be reported as stale once an object the check reads has been loaded or rebuilt since. A rebuilt check is pending until it runs again.

**V10. Independence.** A failed or invalid check must not prevent other checks from running. Nor must a failed or pruned load: a check runs against the data as it stands. Only a run that stops ([P7](/contract/pipelines/#failure)) halts checks.

## Conformance tests

A conforming framework produces the following results.

| Test | Expected result |
|---|---|
| A test's expected and actual results are identical. | It passes. |
| The actual result has one row the expected result does not. | It fails, with one unexpected row and none missing. |
| The expected and actual results have different columns. | The test is invalid, not failed. |
| A test with a primary key differs for one entity. | The difference is reported against that entity's key. |
| An assumption returns no rows. | It passes. |
| An assumption returns three rows. | It fails, with three violations. |
| A check reads an object that cannot be read. | It is invalid, and other checks still run. |
| A check passes, and an object it reads is then reloaded. | Its result is reported as stale. |
| The same test is written in two supported languages. | The same comparison, outcome and record. |

## Implementations

This sheet is implemented by [Weaver](https://weaverstack.dev/), for Microsoft Fabric: [Test documents](https://docs.weaverstack.dev/reference/weaver-documents/test/) and [Assumption documents](https://docs.weaverstack.dev/reference/weaver-documents/assumption/).

## See also

**Other sheets:** [Tables](/contract/tables/), [Files](/contract/files/), [Pipelines](/contract/pipelines/).

**In the book:** [Tests and assumptions](/docs/quality-reliability/tests-and-assumptions/), [Fault tolerance](/docs/quality-reliability/fault-tolerance/).

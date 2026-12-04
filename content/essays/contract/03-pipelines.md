---
title: Pipelines
nav_title: Pipelines
url: /contract/pipelines/
weight: 3
label: Contract · Sheet 3
lede: The order objects load in, what happens when one fails, and the state a pipeline keeps about itself.
description: The data engineering contract for pipelines. It covers dependency order, failure, and the pipeline state available to the pipeline's own logic, starting with the bookmark.
---

A pipeline is every declared [table](/contract/tables/) and [folder](/contract/files/) in a project, and every run of them. This sheet covers what holds between objects: the order in which they load, what happens when one fails, and the state the pipeline keeps.

## Syntax

A pipeline has no header of its own. Three keys in each object's header belong to the pipeline:

```text
[ Dependencies: { [] |
    - qualified_name
    [ ...n ] } ]
[ Static: { false | true } ]
[ Fault tolerance: { continue | block | stop } ]
```

The conventions are those of the [Tables](/contract/tables/#syntax) syntax.

## Example

`Cake.SalesProductionMap` links each cake sale to the production batch it was made from. Its logic finds the batch through a helper the framework cannot inspect, so it declares its dependencies.

```yaml
Table ID: Cake.SalesProductionMap
Description: Which production batch each cake sale was made from, so that a quality failure in production can be traced to the customers who bought from that batch.
Lineage: Cake.Sales and Cake.Production, matched by the bake reference each system records.
Dependencies:
  - Cake.Sales
  - Cake.Production
```

`CakeV2.Sales` is declared `Incremental: true`. On each load, its logic asks for the export files changed since its bookmark, and returns the latest state of the sales in them. Sales it does not return are left alone. If the load fails, the bookmark stays where it was, and the next load asks for the same files again.

In these examples, the engineer declares what each object reads, where the framework cannot infer it, and writes the logic that produces its rows.

The framework does the rest. It runs each object after the objects it reads. When a load fails, it skips the loads that depend on it and runs the others. It keeps each object's bookmark, and moves it only when the load succeeds.

The engineer writes none of this, and can expect it of any conforming framework.

## Keys

| Key | Default | Meaning |
|---|---|---|
| `Dependencies` | Inferred | The objects this object reads. A declared list replaces inference. `Dependencies: []` declares that there are none. |
| `Static` | `false` | Whether the object loads only once. After a clean load, ordinary runs skip it. |
| `Fault tolerance` | From the run | What a failure of this object does to the rest of the run: `continue`, `block` or `stop` ([P7](#failure)). |

## Run options

| Option | Meaning |
|---|---|
| Selection | The objects to run, optionally with their ancestors or descendants. |
| Fault tolerant | Whether a load may publish around rejects within its reject threshold, and what an undeclared `Fault tolerance` key means. It can make a run stricter than a declaration, never looser ([P8](#failure)). |
| Reload | Rebuild the selected tables from nothing. |
| Waive stability thresholds | Allow an intended large change, for this run only. |

## Remarks

### Dependencies

An object depends on every object it reads. The dependencies form a graph, and the graph determines the order of every run: producers before consumers.

Dependencies are normally inferred from the logic: a SQL query names its relations, and a Python program imports the objects it uses. Inference keeps the graph in step with the code. Where a framework cannot inspect a language, its objects declare their dependencies instead. They are declared where inference is wrong or impossible, such as dynamic SQL, a read through a helper library, or a reference the framework cannot see.

| Declaration | Dependencies |
|---|---|
| `Dependencies` omitted | Inferred from the logic, where the framework can inspect the language. Otherwise an error. |
| `Dependencies: [A, B]` | Exactly `A` and `B`. The list replaces inference; it does not add to it. |
| `Dependencies: []` | None, even if the logic appears to read other objects. |

Only what an object reads creates a dependency; `Lineage` and `Foreign keys` do not.

### Pipeline state

Pipeline state is the record of each object's loads: its current status, its history of attempts, its change statistics and its bookmark. It is kept as data in the same catalogue as the declarations ([P10](#state)), and an object's logic can read its own bookmark, and those of the objects it reads ([P11](#state)).

### The bookmark

A bookmark is the instant immediately before an object's latest clean load began reading its sources. An incremental load reads what its sources changed after it:

```text
change datetime > bookmark
```

The change datetime comes from the source: `Row update datetime` on a managed table, the change record of a managed folder, or the change information an external source supplies. The bookmark belongs to the consumer.

The bookmark is recorded by the framework. It is not derived from the data in the target, such as the largest datetime the target holds.

How the logic reads its bookmark is the framework's choice.

## Guarantees

### Order

**P1. Inference.** Where `Dependencies` is absent, the framework must infer dependencies from the logic in each language it can inspect statically, and must record what it inferred. In a language it cannot inspect, it must require `Dependencies` to be declared, and treat a missing declaration as an error rather than as no dependencies.

**P2. Declaration.** Where `Dependencies` is present, it must replace inference entirely. Every declared entry must resolve to a declared object; an entry that does not is an error.

**P3. Order.** The framework must finish every producer before any consumer of it begins, except across an edge broken under P4. Objects with no path between them may run concurrently.

**P4. Cycles.** Where dependencies form a cycle, the framework must either reject it before any work starts, or break it deterministically: the same edge is broken on every run, the object across that edge reads its producer's last published state, and the cycle is reported in the run's record. It must never deadlock or choose a different order from run to run.

**P5. Visible graph.** The resolved graph must be recorded in the catalogue, so that an engineer can ask what an object depends on and what depends on it.

### Failure

**P6. Outcomes.** Every object in a run must receive a recorded outcome: succeeded, succeeded with rejects, failed, aborted, skipped, or pending (not reached). A load pruned from the run ([P7](#failure)) is not run and receives no outcome. Tests and assumptions are never pruned: they run and record their real outcome.

**P7. Fault tolerance.** A fault is anything that keeps a load from publishing all it staged: an error, a stability breach, or rejected rows or files. For each object:

1. **Thresholds** decide whether the object publishes. A load that breaches its delete or update threshold ([T5](/contract/tables/#check)) must abort, leaving the target unchanged; only a waiver for that run overrides it. A load whose rejects exceed its `Reject percentage threshold` ([T6](/contract/tables/#check), [F5](/contract/files/#check)) must abort, leaving the target unchanged, and the stability waiver does not override it. At or under the reject threshold, the accepted rows or files are published.
2. **`Fault tolerance`** decides what a failure of the object, an error or an abort from any threshold, does to the rest of the run. Under `continue`, its dependants run on its last published state, and everything else continues. Under `block`, the loads in the whole chain beneath it are pruned from the run: they are not run and nothing is recorded for them. Independent branches continue. Tests and assumptions are not pruned: they run against the data as it stands, which is their point, and record their real outcome. Under `stop`, no new work starts anywhere in the run, tests and assumptions included.

Objects that ran on the last published state of a failed ancestor, or were pruned beneath it, must be reported as stale, because their ancestor failed.

**P8. Precedence.** Where `Fault tolerance` is undeclared, it follows the run: `continue` in a fault-tolerant run, `stop` otherwise. The run option can make a run stricter than a declaration, never looser. Without fault tolerance in the run, any reject aborts the load and every failure stops the run, whatever the object declares; with it, a declared `block` or `stop` still holds. A failure must never be reported as a success, and a run with any failure must not report itself as succeeded.

**P9. Rerun.** Rerunning from the current state must be a sufficient remedy for a failed run. The framework should be able to select only the objects that are not current.

### State

**P10. State as data.** For every loadable object, the framework must keep, in a queryable catalogue:

- its current load status;
- an append-only log of load attempts;
- change statistics for each completed load;
- its bookmark.

**P11. State available to the logic.** An object's authored logic must be able to read its own bookmark, in every language the framework supports. It must also be able to read the bookmarks of the objects it reads, as a safe signal of how far each has loaded: a bookmark read this way must never claim more than that object has loaded cleanly.

**P12. Bookmark ownership.** Each consuming object owns its bookmark. Two objects reading the same source keep separate bookmarks, and loading one must not move the other's.

**P13. Bookmark timing.** The bookmark must be set to the instant *before* the load began reading. A change that lands while the load is running is therefore later than the bookmark, and is read again by the next load rather than missed. Because a table applies only genuine changes ([T3](/contract/tables/#check)), reading a change twice does not duplicate it.

**P14. Bookmark advance.** The bookmark must advance only when a load completes cleanly, including a load that found nothing. It must not advance on a failed, aborted or skipped load, on one that published with rejects, or for an object pruned from the run. The next load then asks again for the same window.

**P15. Initial bookmark.** Before an object's first clean load, its bookmark must hold a fixed lower bound, such as `1900-01-01`, so that the first load reads all available history.

**P16. Bookmark reset.** When an object is rebuilt or reloaded, its bookmark must be reset to the starting point, because the new object has processed nothing.

**P17. Time basis.** Bookmarks and the change datetimes of managed tables and folders must share one time basis, such as UTC, and must be written by the load itself. With dependency order (P3), this guarantees that everything a producer wrote carries a datetime earlier than its consumer's next bookmark.

### Record

**P18. Run record.** Every run must be recorded under an identifier of its own. Under it, the framework must record each object's outcome ([P6](#failure)), with its start and end, and for each completed load the rows or files staged, inserted, updated, deleted and rejected ([T12](/contract/tables/#record), [F8](/contract/files/#apply-and-record)). The record must be kept as data that can be queried.

**P19. Row to run.** Every row a load inserts or changes must carry the same change datetime ([T8](/contract/tables/#apply)), and the load's entry in the run record must contain that datetime. A row then leads to the load that last wrote it, and the load to its run.

## Conformance tests

A conforming framework produces the following results.

| Test | Expected result |
|---|---|
| A load fails. | Its bookmark is unchanged. The next load reads the same window. |
| A load finds nothing to do. | It succeeds, and its bookmark advances. |
| A source row changes while its consumer is loading. | The next load reads it, and applies it exactly once. |
| Two tables read the same source; only one is loaded. | Only that table's bookmark moves. |
| A producer fails without fault tolerance. | Nothing new starts; its consumers stay pending; every object in the run has an outcome. |
| A producer that declares `Fault tolerance: continue` fails, in a run without fault tolerance. | The same: nothing new starts. |
| A producer fails with fault tolerance and no `Fault tolerance` key. | Independent branches complete, and its consumers run on its last published state and are reported as stale. The run reports partial success, not success. |
| A producer that declares `Fault tolerance: block` fails, with fault tolerance. | Every load beneath it is pruned: not run, no outcome recorded, and reported as stale. Tests and assumptions beneath it still run. Independent branches complete. |
| A test on a table pruned beneath a failed `block` producer, with fault tolerance. | The test runs and records its outcome. |
| A producer that declares `Fault tolerance: stop` fails, with fault tolerance. | Nothing new starts anywhere in the run. |
| A delete threshold is breached in a fault-tolerant run. | The load aborts, the target is unchanged, and the abort follows the object's `Fault tolerance`. |
| A table is reloaded. | Its bookmark returns to the starting point, and the load reads all history. |
| The authored logic, in each supported language, asks for its bookmark. | It receives the same value. |
| A table's producer fails, and the table's logic reads the producer's bookmark. | The bookmark it reads has not moved past the producer's last clean load. |
| A SQL table reads two tables and declares no dependencies. | Both are inferred, recorded, and loaded first. |
| The same table declares `Dependencies: [Cake.Sales]`. | Only `Cake.Sales` is a dependency. |
| A table declares a dependency on an object that does not exist. | The declaration is rejected before any work starts. |
| A run loads three tables. | One run identifier; under it, an outcome, start and end for each table, and the rows staged, inserted, updated, deleted and rejected for each completed load. |
| Pick any row of a managed table. | Its `Row update datetime` falls within exactly one load's recorded entry for that table, and that entry names its run. |

## Implementations

This sheet is implemented by [Weaver](https://weaverstack.dev/), for Microsoft Fabric: [Incremental loading](https://docs.weaverstack.dev/reference/incremental-loading/) and [Load behaviour](https://docs.weaverstack.dev/reference/operation-behaviour/load/).

## See also

**Other sheets:** [Tables](/contract/tables/), [Files](/contract/files/), [Tests and assumptions](/contract/tests/).

**In the book:** [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/#log-bookmarks-and-change-statistics), [Tracking changes](/docs/efficient-stable-pipeline/tracking-changes/), [Load dependencies](/docs/efficient-stable-pipeline/load-dependencies/).

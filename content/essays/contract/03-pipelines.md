---
title: Pipelines
nav_title: Pipelines
url: /contract/pipelines/
weight: 3
label: Contract · Sheet 3
lede: The order objects load in, what happens when one fails, and the state a pipeline keeps about itself.
description: The data engineering contract for pipelines. Dependency order, failure, and pipeline state available to the pipeline's own logic, of which the minimum is the bookmark.
---

A pipeline is every declared [table](/contract/tables/) and [folder](/contract/files/) in a project, and every run of them. This sheet covers what holds between objects: the order in which they load, what happens when one fails, and the state the pipeline keeps.

## Syntax

A pipeline has no header of its own. Two keys in each object's header belong to the pipeline:

```text
[ Dependencies: { [] |
    - schema_name.object_name
    [ ...n ] } ]
[ Static: { false | true } ]
```

The conventions are those of the [Tables](/contract/tables/#syntax) syntax.

## Example

`Cake.SalesProductionMap` links each cake sale to the production batch it was made from, so that a quality failure can be traced to the customers who bought from that batch. Its logic finds the batch through a helper the framework cannot see into, so it declares its dependencies.

```yaml
Table ID: Cake.SalesProductionMap
Description: Which production batch each cake sale was made from, so that a quality failure in production can be traced to the customers who bought from that batch.
Lineage: Cake.Sales and Cake.Production, matched by the bake reference each system records.
Dependencies:
  - Cake.Sales
  - Cake.Production
```

`CakeV2.Sales` is declared `Incremental: true`. On each load, its logic asks for the export files changed since its bookmark, and returns the latest state of the sales in them. Sales it does not return are left alone. If the load fails, the bookmark stays where it was, and the next load asks for the same files again.

## Keys

| Key | Default | Meaning |
|---|---|---|
| `Dependencies` | Inferred | The objects this object reads. A declared list replaces inference. `Dependencies: []` declares that there are none. |
| `Static` | `false` | Whether the object loads only once. After a clean load, ordinary runs skip it. |

## Run options

| Option | Meaning |
|---|---|
| Selection | The objects to run, optionally with their ancestors or descendants. |
| Fault tolerant | Whether independent work continues after a failure. |
| Reload | Rebuild the selected tables from nothing. |
| Waive stability thresholds | Allow an intended large change, for this run only. |

## Remarks

### Dependencies

An object depends on every object it reads. The dependencies form a graph, and the graph determines the order of every run: producers before consumers.

Dependencies are normally inferred from the logic: a SQL query names its relations, and a Python program imports the objects it uses. Inference keeps the graph in step with the code. They are declared where inference is wrong or impossible, such as dynamic SQL, a read through a helper library, or a reference the framework cannot see.

| Declaration | Dependencies |
|---|---|
| `Dependencies` omitted | Inferred from the logic. |
| `Dependencies: [A, B]` | Exactly `A` and `B`. The list replaces inference; it does not add to it. |
| `Dependencies: []` | None, even if the logic appears to read other objects. |

`Lineage` and `Foreign keys` do not create dependencies. Only what an object reads does.

### Pipeline state

Each load leaves facts about itself: its outcome, what it changed, and how far it has read. The contract treats these facts as an input to the next load. Pipeline state must therefore be kept as data, in the same catalogue as the declarations, rather than only in an orchestrator's run history. It must also be available to the object's own logic, in the language that logic is written in. The minimum is the bookmark.

### The bookmark

A bookmark is the instant immediately before an object's latest clean load began reading its sources. An incremental load reads what its sources changed after it:

```text
change datetime > bookmark
```

The change datetime comes from the source: `Row update datetime` on a managed table, the change record of a managed folder, or the change information an external source supplies. The bookmark belongs to the consumer. The two are needed together. A bookmark without change datetimes records when the consumer last ran, but not what changed since. Change datetimes without a bookmark record what changed, but not relative to what.

A bookmark cannot be inferred from the target, for example from the largest datetime the target holds. A delete leaves no row behind. A table with several sources has several clocks. A load that found nothing writes nothing. A maximum cannot distinguish a clean boundary from a partial one. Progress must therefore be recorded.

The logic reads its own bookmark in whatever language it is written in. How it does so is the framework's choice. Weaver, for example, gives Python logic `self.bookmark()` and SQL logic a `_.Bookmark` table.

## Guarantees

### Order

**P1. Inference.** Where `Dependencies` is absent, the framework must infer dependencies from the logic, in every language it supports, and must record what it inferred.

**P2. Declaration.** Where `Dependencies` is present, it must replace inference entirely. Every declared entry must resolve to a declared object; an entry that does not is an error.

**P3. Order.** The framework must finish every producer before any consumer of it begins. Objects with no path between them may run concurrently.

**P4. Cycles.** Objects changed in one run must not form a cycle. A cycle among them must be rejected before any work starts.

**P5. Visible graph.** The resolved graph must be recorded in the catalogue, so that an engineer can ask what an object depends on and what depends on it.

### Failure

**P6. Outcomes.** Every object planned for a run must receive a recorded outcome: succeeded, succeeded with rejects, failed, aborted, blocked (an upstream object did not succeed), skipped, or pending (not reached).

**P7. Fail fast by default.** Without fault tolerance, the first failure must stop new work from starting. Its dependants are blocked.

**P8. Fault tolerance on request.** With fault tolerance, independent branches must continue, and an object with rejected rows may publish its accepted ones. A failure must never be reported as a success, and a run with any failure must not report itself as succeeded.

**P9. Rerun.** Rerunning from the current state must be a sufficient remedy for a failed run. The framework should be able to select only the objects that are not current.

### State

**P10. State as data.** For every loadable object, the framework must keep, in a queryable catalogue:

- its current load status;
- an append-only log of load attempts;
- change statistics for each completed load;
- its bookmark.

**P11. State available to the logic.** An object's authored logic must be able to read its own bookmark, in every language the framework supports.

**P12. One bookmark per consumer.** The bookmark belongs to the consumer, not the source. Two objects reading the same source keep separate bookmarks, and loading one must not move the other's.

**P13. The bookmark leads.** The bookmark must be set to the instant *before* the load began reading. A change that lands while the load is running is therefore later than the bookmark, and is read again by the next load rather than missed. Because a table applies only genuine changes ([T3](/contract/tables/#check)), reading a change twice does not duplicate it.

**P14. Only a clean load moves it.** The bookmark must advance only when a load completes cleanly, including a load that found nothing. It must not advance on a failed, aborted, blocked or skipped load, or on one that published with rejects. The next load then asks again for the same window.

**P15. A known starting point.** Before an object's first clean load, its bookmark must hold a fixed lower bound, such as `1900-01-01`, so that the first load reads all available history.

**P16. Reset on rebuild.** When an object is rebuilt or reloaded, its bookmark must be reset to the starting point, because the new object has processed nothing.

**P17. One time basis.** Bookmarks and the change datetimes of managed tables and folders must share one time basis, such as UTC, and must be written by the load itself. With dependency order (P3), this guarantees that everything a producer wrote carries a datetime earlier than its consumer's next bookmark.

## Conformance tests

A conforming framework produces the following results.

| Test | Expected result |
|---|---|
| A load fails. | Its bookmark is unchanged. The next load reads the same window. |
| A load finds nothing to do. | It succeeds, and its bookmark advances. |
| A source row changes while its consumer is loading. | The next load reads it, and applies it exactly once. |
| Two tables read the same source; only one is loaded. | Only that table's bookmark moves. |
| A producer fails without fault tolerance. | Its consumers are blocked; nothing new starts; every planned object has an outcome. |
| A producer fails with fault tolerance. | Independent branches complete. The run reports partial success, not success. |
| A table is reloaded. | Its bookmark returns to the starting point, and the load reads all history. |
| The authored logic, in each supported language, asks for its bookmark. | It receives the same value. |
| A SQL table reads two tables and declares no dependencies. | Both are inferred, recorded, and loaded first. |
| The same table declares `Dependencies: [Cake.Sales]`. | Only `Cake.Sales` is a dependency. |
| A table declares a dependency on an object that does not exist. | The declaration is rejected before any work starts. |

## See also

**Other sheets:** [Tables](/contract/tables/), [Files](/contract/files/), [Tests and assumptions](/contract/tests/).

**In the book:** [Load mechanics](/docs/efficient-stable-pipeline/load-mechanics/#log-bookmarks-and-change-statistics), [Tracking changes](/docs/efficient-stable-pipeline/tracking-changes/), [Load dependencies](/docs/efficient-stable-pipeline/load-dependencies/).

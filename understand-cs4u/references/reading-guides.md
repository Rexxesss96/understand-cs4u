# Reading guides

One short guide per language or notation. Each guide says what the
language works on, the order to read it in, how to trace it by hand and
the typical traps. Use only the guide you need.

## Contents
- Code: general code, functional style
- Queries: SQL, Cypher (Neo4j), MongoDB, Cassandra (CQL), Elasticsearch
- Data pipelines: MapReduce, Spark
- Notations: UML diagrams, ER diagrams, grammars, contracts, formal
  specifications (abstract data types)

---

## General code (Python, Java, JavaScript, Scala...)
- **Works on:** values stored in variables and objects.
- **Order:** top to bottom, but a function call jumps into the function
  and comes back. Read the entry point first (main, the exported
  function, the test), then follow the calls.
- **Trace:** a table with one column per variable and one row per step.
- **Traps:** a variable changed in one place and read in another
  (aliasing); a loop running one time more or less than expected; code
  that only defines things and code that actually runs them.

## Functional style (Haskell, JS/Scala pipelines, map/filter/reduce)
- **Works on:** values passed from one function to the next. Nothing is
  changed in place.
- **Order:** nested calls `f(g(x))` from the inside out; method chains
  and pipes (`xs.map(...).filter(...)`, `x |> f`) from left to right.
- **Trace:** a small list and its new version after each function.
- **Traps:** a closure remembers the variables around it when it was
  created; lazy evaluation (Haskell) computes a value only when it is
  needed; `reduce` and `fold` start from an initial value that is easy
  to miss.

---

## SQL
- **Works on:** rows of tables.
- **Order (how the database runs it):** FROM and JOINs, WHERE, GROUP BY,
  HAVING, SELECT (window functions are computed here, QUALIFY filters
  right after, where supported), DISTINCT, ORDER BY, LIMIT.
- **WITH queries:** each named step (CTE) is a temporary table; read
  them in order and show a few rows after each one.
- **Subqueries:** from the inside out.
- **Trace:** small tables of 3 to 5 rows, shown after every clause.
- **Traps:** `= NULL` is never true (use `IS NULL`); a JOIN can multiply
  rows; WHERE filters rows before grouping, HAVING filters groups after;
  `COUNT(*)` counts rows, `COUNT(col)` skips NULLs; an alias defined in
  SELECT cannot be used in WHERE, because WHERE runs first; a condition
  on the right table of a LEFT JOIN placed in WHERE turns it into an
  inner join.

## Cypher (Neo4j)
- **Works on:** a graph of nodes (with labels and properties) and
  relationships (with a type, a direction and properties).
- **Order:** MATCH (draw the pattern as circles and arrows first), WHERE
  (filters the matches), WITH (closes one part of the query: only the
  variables listed go on, and aggregations happen here), RETURN, then
  ORDER BY, SKIP, LIMIT.
- **Syntax keys:** `(p:Person {name:'Ann'})` is a node with variable
  `p`, label `Person` and a property; `-[r:KNOWS]->` is a relationship
  with variable `r`, type `KNOWS` and a direction; `*1..3` means one to
  three relationships.
- **Trace:** a tiny graph drawn as text; list every match of the pattern
  as one row, then apply WITH and RETURN to those rows.
- **Traps:** the direction of the arrow; the variable name is not the
  label; one node can appear in many matches, so count matches with
  `count(x)` but nodes with `count(DISTINCT x)`; in RETURN and WITH the
  non-aggregated values are the grouping keys; `*1..3` counts
  relationships, not nodes; a filter before or after WITH can give
  different results.

## MongoDB
- **Works on:** JSON documents in collections. A document can contain
  nested documents and arrays.
- **find(filter, projection):** the filter is a document of conditions
  (all must be true); the projection chooses the fields to return.
  `.sort()`, `.skip()` and `.limit()` are applied in this order whatever
  order they are written in.
- **Aggregation pipeline:** read one stage at a time, in the order
  written; the output of one stage is the input of the next ($match,
  $project, $unwind, $group, $lookup, $sort, $limit...).
- **Trace:** 2 or 3 small documents, shown after every stage.
- **Traps:** `$unwind` makes one document per array element and, by
  default, drops documents whose array is missing or empty; in `$group`
  the `_id` is the grouping key; field paths inside stages need a `$`
  (`"$price"`); a condition on an array field is true if any element
  matches, use `$elemMatch` when several conditions must hold on the
  same element.

## Cassandra (CQL)
- **Works on:** tables designed for one query each. The primary key is
  `((partition key), clustering columns)`: the partition key decides on
  which node the rows live, the clustering columns decide their order.
- **Order:** read the table definition first, then the query; check
  which part of the key each condition uses.
- **Traps:** it looks like SQL but is not: WHERE must give the whole
  partition key with equality, ranges are allowed only on clustering
  columns in their order, there are no joins. `ALLOW FILTERING` usually
  means the table was designed for a different query.

## Elasticsearch (query DSL)
- **Works on:** JSON documents in an index, with text split into words
  (an inverted index: word → documents that contain it).
- **Order:** read the `bool` query part by part: `must` and `should`
  give a relevance score, `filter` and `must_not` only say yes or no.
  Aggregations (`aggs`) are a separate part computed on the matching
  documents.
- **Traps:** `match` searches analyzed full text, `term` searches an
  exact value, so `term` on a text field often finds nothing; putting an
  exact condition in `must` instead of `filter` changes the score.

---

## MapReduce
- **Works on:** records of a big file, split across machines.
- **Order:** map (each record becomes zero or more key-value pairs),
  shuffle (all pairs with the same key are grouped), reduce (each key
  with its list of values becomes the result).
- **Trace:** 3 or 4 records; a table of the pairs after map, the groups
  after shuffle, the output after reduce.
- **Traps:** a reducer sees one key at a time and nothing else; there is
  no shared state between mappers; to join two datasets, both mappers
  emit the join key and tag the value with its source, and the reducer
  combines them.

## Spark
- **Works on:** DataFrames (tables) or RDDs (distributed collections),
  split across machines.
- **Order:** a chain of transformations (`select`, `filter`, `groupBy`,
  `join`, `map`) read from top to bottom. They are lazy: nothing runs
  until an action (`count`, `show`, `collect`, `write`).
- **Trace:** a small table after each transformation.
- **Traps:** thinking each line runs when it is written; `collect()`
  brings all the data to one machine; operations that regroup data by
  key (shuffle) are the expensive ones.

---

## UML diagrams
- **Class diagram:** read classes first (name, attributes, operations),
  then inheritance (line with an empty triangle; dashed for interfaces),
  then associations with their multiplicity, read in both directions
  ("one Order has 1..* Items", "each Item belongs to one Order").
  Filled diamond: composition (the part lives and dies with the whole);
  empty diamond: aggregation; dashed arrow: dependency.
- **Sequence diagram:** time goes from top to bottom; each vertical line
  is an object; each arrow is a call. Trace it like code.
- **Traps:** reading multiplicity on the wrong end of the line;
  confusing composition and aggregation.

## ER diagrams
- **Works on:** entities, their attributes and the relationships between
  them, with cardinalities.
- **Order:** entities and their keys, then relationships, then
  cardinalities in both directions, then special cases (weak entities,
  ISA hierarchies).
- **Traps:** cardinality notations differ between books: check the
  convention used in the course.

## Grammars (BNF, EBNF, PEG parsers such as Parboiled)
- **Works on:** rules that say which strings belong to a language.
- **Order:** start from the start rule and expand rules downwards.
- **Trace:** derive a short valid input by hand and draw its parse tree;
  then try an invalid one and find the rule where it fails.
- **Traps:** in a PEG the choice is ordered, the first alternative that
  matches wins, so the order of alternatives matters; repetition `*`
  also accepts zero items.

## Contracts (Design by Contract)
- **Works on:** the state of an object before and after each call.
- **Keys:** `require` is the precondition (the caller must make it
  true), `ensure` is the postcondition (the method promises it), the
  invariant must hold between any two calls.
- **Trace:** write the state, then for each call check the precondition
  on the state before and the postcondition on the state after.
- **Traps:** a broken precondition is the caller's fault, a broken
  postcondition is the method's fault.

## Formal specifications (abstract data types with axioms)
- **Works on:** functions described only by their types and by axioms
  (equations).
- **Order:** classify the functions by their type first, using the
  course's terms (for example constructors, queries, commands), then read
  each axiom as a rewrite rule from left to right.
- **Trace:** take a small expression and rewrite it with the axioms
  until it cannot change any more.
- **Traps:** an expression that no axiom can rewrite is a sign that the
  specification is not complete.

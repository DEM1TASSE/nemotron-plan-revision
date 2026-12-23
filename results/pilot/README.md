# Exploratory pilot

This was a four-task run on an earlier version of the environment. The [pilot score table](scores.csv) covers all four tasks. The two saved T1 traces support the example in the [writeup](../../writeup/take-home-writeup.md):

- [T1 Revision](T1-revision-pilot.json) updates the itinerary after the replacement train arrives at Garden.
- [T1 Static](T1-static-pilot.json) plans from scratch on the revised catalog.

Both runs selected hotel `Q815` near Garden station with reception in Brook, and courier `Q376`, which serves Garden. The pilot Static condition used the revised catalog. The final benchmark's Static condition uses the original catalog. The pilot records are supplied for inspection and the reported offline verifier scores the final benchmark.

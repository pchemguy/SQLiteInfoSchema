# Milestone 14.1. Typed catalog instances and views

The four companion views read local helpers that support explicit schema selection. The views retain their existing main-schema results, and the full catalog and legacy shortcuts remain available.

Both Linux SQLite 3.55.0 build variants passed 160 pytest cases at both entry points. Coverage includes default argument forms, bound and quoted schema names, temp and attached catalog queries, correlated scans, read authorization, custom-prefixed views with either trust setting, attached catalog rollback, and failed helper creation with successful retry.

[Delivery milestone #42](https://github.com/pchemguy/SQLiteInfoSchema/milestone/42)

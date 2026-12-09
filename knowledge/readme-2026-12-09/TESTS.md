TESTS, README refresh 2026-12-09

Date: 2026-12-09, America/Los_Angeles. Local run started about 12:18 PM and finished about 12:36 PM. Pine run started about 12:45 PM and finished about 12:52 PM.

Local command, run once in <repo>:
.venv\Scripts\python.exe -m pytest tests -q, with TMPDIR, TEMP and TMP set to D:\Temp\pp-tmp. Full log kept at D:\Temp\pp-tmp\pytest-local-2026-12-09.log.

Local exact totals, from the pytest summary line in that log:
4 failed, 3375 passed, 49 skipped, 61 xfailed, 9 xpassed, 617 warnings in 1101.02s (0:18:21). Pytest exit code was 1.
Failed tests: tests/test_ai_bridge.py::test_the_selftest_warms_the_local_model_before_it_runs_the_ladder; tests/test_counterpoint_z3.py::test_turning_minimisation_off_shows_the_raw_core_is_not_minimal; tests/test_meta_client.py::test_committed_cache_is_keyed_correctly_and_replays_offline; tests/test_osm_to_map.py::test_cached_place_never_re_queries_overpass.

Pine command:
<home>\AppData\Local\Python\bin\python.exe "<workspace>\Shared\projects\arananet\pine\pine_offload.py" --shards 3 --name readme-tests
Pine exit code was 0. Stdout said zip bytes 39422217, files 245, shards 3, and done readme-tests-2 completed, done readme-tests-1 completed, done readme-tests-0 completed. Full stdout log kept at D:\Temp\pp-tmp\pine-readme-tests-2026-12-09.log. Per shard pytest totals were read from <workspace>\Shared\projects\arananet\pine\data\results\offload-readme-tests-0.json, offload-readme-tests-1.json and offload-readme-tests-2.json; Pine stdout itself does not print pytest totals.

Pine exact totals per shard, from the pytest summary lines in those result files:
Shard readme-tests-0: 1061 passed, 63 skipped, 17 xfailed, 1 xpassed, 155 warnings in 279.39s (0:04:39), 0 failed. SUMMARY passed=1061 failed=0.
Shard readme-tests-1: 2 failed, 1036 passed, 61 skipped, 3 deselected, 25 xfailed, 2 xpassed, 355 warnings in 230.36s (0:03:50). SUMMARY passed=1036 failed=2. Failed tests: tests/test_check_readme.py::test_the_real_readme_passes_the_real_tree; tests/test_check_readme.py::test_the_exempt_run_output_is_printed_with_its_reason.
Shard readme-tests-2: 1097 passed, 62 skipped, 28 xfailed, 2 xpassed, 70 warnings in 166.79s (0:02:46), 0 failed. SUMMARY passed=1097 failed=0.

Pine exact totals, summed across the three shards:
3194 passed, 2 failed, 186 skipped, 3 deselected, 70 xfailed, 5 xpassed, 580 warnings.

D: free space, measured with df:
Before the local run: 16556548096 bytes available, df -h showed 16G available on a 477G volume.
Right after the local run, before clearing D:\Temp\pp-tmp\pytest-of-naran: 2496532480 bytes available, df -h showed 2.5G available. That was below the 15 GB floor, so the clear was done before any further work.
After clearing D:\Temp\pp-tmp\pytest-of-naran: 44108546048 bytes available, df -h showed 42G available. The folder no longer exists.
After the Pine run: 51680051200 bytes available, df -h showed 49G available. D: stayed above the 15 GB floor after the clear.

# Local Postman regression results

## Executed on 14 October 2026

Tests were executed in the Postman desktop app's local Collection Runner
against the local Django backend. No Postman CLI or external HTTP test runner
was used. These are project tests, not the official Academy PM suite.

| Run | Requests | Assertions | Passed | Failed | Skipped | Execution errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial setup and validation | 136 | 312 | 311 | 1 | 0 | 0 |
| Corrected missing-board request | 1 | 2 | 2 | 0 | 0 | 0 |
| Permissions and cleanup | 36 | 75 | 75 | 0 | 0 | 0 |
| Complete repeat run | 172 | 387 | 387 | 0 | 0 | 0 |

The initial failure was in the test assertion: missing `board` produced a
controlled HTTP 400 JSON list, while the test expected a JSON object. The
assertion was corrected to check a nonempty list, saved in Postman, and rerun.
No backend source change was required. The full saved collection then passed.

## Scope

- Existing-user login, invalid credentials and registration error cases.
- Authenticated email lookup, invalid input, missing users and authentication.
- Board creation, visibility, details, partial updates, counters and deletion.
- Task creation, assignment validation, partial updates and board immutability.
- Separate assignee/reviewer lists, documented response fields and comment counts.
- Comment creation, chronology, actual authors, empty input and URL/task matching.
- Missing/invalid tokens, outsider access, unsupported methods and missing objects.
- Distinct task creator, board owner and comment author rights, including authors
  and creators removed from membership and owners without membership.
- Empty HTTP 204 bodies, task/comment cascades, board/task/comment cascades,
  repeated deletion and absence of the disposable boards after cleanup.

Successful registration was checked manually through the provided frontend on
Day 10, with password entry and privacy confirmation completed by the user.
The Runner intentionally uses existing test accounts and does not create new
credentials. All collection fixtures were newly created disposable test data;
the API checks for permission changes and deletion target captured fixture IDs.

## Files and reproduction

`kanmind-regression.postman_collection.json` was exported through the Postman
app after the successful full run. Public export metadata and runtime variable
values were cleared, while base URL and fixture configuration were retained.
No actual password or token is included. The environment example is empty.

1. Start Django on `http://127.0.0.1:8000`.
2. Import the collection and environment example into the Postman desktop app.
3. Use existing local fictional test accounts: the owner login request uses
   `erika.tag2@example.com`; the member request uses `max@example.com`.
   Both use `test_password`. Adapt those login requests and the duplicate-email
   registration case if your local account emails differ.
4. Set the private environment's `test_password`, `outsider_token` and
   `outsider_id` to match an existing unrelated third account. Never commit or
   publish an environment export containing these values.
5. Select that environment. Run the complete collection with one iteration
   and Keep variable values enabled. Login captures role IDs/tokens; creation
   captures board/task/comment IDs. Run the requests in their saved order.
6. The second folder intentionally changes memberships and permanently deletes
   only the new fixtures. Do not replace its captured IDs with existing data.
7. Inspect Passed, Failed, Skipped and Errors. A passing request status alone
   is not a substitute for checking the assertions.

The two folders can be run separately, but folder 01 must precede folder 02.
If a run stops before cleanup, inspect the captured fixture IDs and finish
cleanup before starting a new setup run, which resets those variables.

The original successful local run used the unrelated test account with ID 3.
Other installations must supply their own role accounts and IDs; this is not a
zero-configuration test of a fresh database. The sanitized export itself has
not been reimported with a different installation's accounts.

## Day 12 board response correction - 14 October 2026

The official board-detail response example omits `board` inside nested tasks.
A separate BoardTaskSerializer now returns those documented fields, while
personal task lists retain the board ID. Request 067's exact-key assertion was
updated and saved in the Postman app and the public collection file.

Targeted app requests passed: board details returned HTTP 200 with three
passing assertions; assigned-to-me and reviewing each returned HTTP 200 with
five passing assertions, including documented task and user fields.

The full collection was then rerun in the Postman desktop app with explicit
approval for its new disposable fixtures and cleanup:

| Requests | Assertions | Passed | Failed | Skipped | Execution errors |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 172 | 387 | 387 | 0 | 0 | 0 |

Cleanup checks confirmed deletion of the new fixture boards (IDs 13 and 14),
task/comment cascades and absence of both boards from the final owner list.
The results were observed in the app; this is not an official Academy PM run.

## Remaining acceptance work

### Additional Task DELETE ID checks

Four authenticated DELETE requests were sent through the Postman desktop app
using the existing missing-task request with temporary URL substitutions:

| Task ID | Observed status | Interpretation |
| --- | ---: | --- |
| `abc` | 404 | Noninteger path does not match the integer URL converter. |
| `-1` | 404 | Negative path does not match the integer URL converter. |
| `1.5` | 404 | Decimal path does not match the integer URL converter. |
| `0` | 404 | Numeric path matches, but the task does not exist. |

The documentation lists HTTP 400 for a malformed Task DELETE ID. The first
three cases therefore expose a contract discrepancy with the current routing.
They are additional exploratory checks, outside the earlier passing 172-request
run. No valid task ID was used. The template's original URL was restored and
its test script was not changed. These observations were made before the
following routing correction.

### Task DELETE ID correction and retest

The task detail route now accepts a string ID. For DELETE, the view rejects
IDs that do not consist exclusively of ASCII digits with HTTP 400 before
looking up the object. Numeric missing IDs still return HTTP 404.

Six authenticated requests were sent through the Postman desktop app with
temporary assertions for status and a controlled JSON error object:

| Task ID | Expected and observed status | Assertions |
| --- | ---: | --- |
| `abc` | 400 | 2 passed |
| `-1` | 400 | 2 passed |
| `1.5` | 400 | 2 passed |
| `1.0` | 400 | 2 passed |
| `0` | 404 | 2 passed |
| `999999991` | 404 | 2 passed |

All 12 assertions passed. No existing task was deleted. The request template's
original URL and script were restored and saved.

After the ID-validation correction, the full collection was rerun in the
Postman desktop app: 172 requests and 387 assertions, all 387 passed, with
zero failed or skipped assertions and zero execution errors. The cleanup
requests removed the newly created fixture boards (IDs 15 and 16), their tasks
and comments. The final owner-list assertion confirmed both boards were absent.
The malformed-ID cases above remain separate targeted checks; they are not
included in the 172-request collection. Official Academy PM tests remain open.

- The official Academy PM collection has not been run; the required official
  95% coverage result is not established by these 387 assertions.
- The separate Safari checks were completed on Day 13, as recorded in the
  main README. They are not additional Postman assertions. The local frontend
  status-display issue was corrected; denied board access still shows an empty
  frontend placeholder.
- Installation from a fresh GitHub clone was checked on Day 14. Package
  installation, migrations, interactive admin creation and admin login worked.
  The temporary server was stopped after the check. This was not a new Postman
  run. The project link still needs to be submitted.
- Postman offered the Runner results JSON export only with a paid upgrade in
  this session. This file records the results observed in the app; it is not
  an exported Runner report. The successful run remains in Postman's run history.

## Day 14 targeted fixes - 15 October 2026

A final code review found direct profile access in login and email lookup.
Django admin users can exist without a UserProfile. A shared name helper now
uses the profile name, Django full name or username. Nested user responses
and comment author names use the same helper.

Board creation now explicitly requires a `members` list. Empty lists remain
valid. Partial board updates still preserve members when the field is omitted.

The separate local collection `KanMind Day 14 targeted fixes` was run in the
Postman desktop app using 14 requests and 27 assertions:

- Existing profile login: 200, original full name unchanged.
- Login and email lookup without a profile: 200, username returned as the name.
- Board creation without members: 400 with a members field error.
- Board creation with an empty members list: 201.
- Member changes and title-only PATCH: 200, expected member data preserved.
- Board details and assigned task data: names returned as text without a profile.
- Comment creation and listing: author name returned as text without a profile.
- Approved fixture board deletion: empty 204 response, then 404 on retrieval.

All 27 assertions passed, with zero failed or skipped assertions and zero
execution errors. The new board (ID 18), its task and comment were removed.
The fictional account without a profile remains available locally for repeats.
It was created as test setup through Django, not through the registration API.
The run used temporary variables without keeping their values after the run.
The 172-request collection was not rerun for these fixes; its earlier result
remains recorded above. No official Academy PM result is claimed.

## Mentor review follow-up - 22 October 2026

After moving board and comment counters into annotated database queries, the
complete collection was run again in the Postman desktop app against port 8000.

| Requests | Assertions | Passed | Failed | Skipped | Execution errors |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 172 | 387 | 387 | 0 | 0 | 0 |

The run included counters, nested task responses, partial board membership
updates, permissions and fixture cleanup. The newly created boards (IDs 19 and
20) were deleted by the approved run; their absence was checked afterwards.
This is a local regression result, separate from the mentor's reported result.

The separate frontend was then checked in Safari on port 5500 with backend
port 8000. After logout, the configured local guest login succeeded. Login,
board loading and assigned-task loading returned HTTP 200. The guest's board
list was empty and displayed the corresponding message. No new data was
created; this connection check did not repeat the complete frontend CRUD flow.

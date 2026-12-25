# Moodle results specification

Status: draft for discussion, 25 December 2026. Nothing described here is implemented yet.

## 1. Goal

Moodle shows whether a student has practised in AdaptMath and how far they have progressed.
Moodle requests the data from AdaptMath. AdaptMath never calls Moodle and never learns who a student is.

Moodle receives:

- the number of answered tasks, used for activity completion,
- the number of mastered categories out of those selected for the course,
- the time of the last answer.

Moodle does not receive the knowledge estimate P, individual answers, mistakes, confidence or time spent.
The data does not produce a grade.

## 2. Proposed rules

| Topic | Rule |
|---|---|
| Completion | At least 10 answered tasks. The teacher can change the number in Moodle. |
| Answered task | Correct and incorrect answers count. "Nevím" and autopilot answers do not. |
| Course | Only answers given after opening AdaptMath from that course count. |
| Categories | The teacher selects one or more category groups. No selection means all groups. |
| Mastered category | P is at least `mastery_threshold` (0.9 today) and the category has tasks. |

Mastery belongs to the student, not to the course. A student who mastered a category in one course has it mastered in every course.

## 3. Request

```
GET /results?v=1&course_id=64&groups=derivace,limita&ts=1795790000&nonce=0123456789abcdef0123456789abcdef&sig=...
```

| Parameter | Content | Format |
|---|---|---|
| `v` | format version | `1` |
| `course_id` | Moodle course ID | 1 to 18 digits |
| `groups` | group keys, sorted alphabetically and separated by commas | may be empty, but must be present |
| `ts` | Unix time in seconds | digits |
| `nonce` | single use random value | 32 characters `0-9a-f` |
| `sig` | signature | 64 characters `0-9a-f` |

Group keys come from `GROUP_LABELS` in `tasks/knowledge_weights.py`:
`ss`, `logika`, `funkce`, `monotonie`, `konvex`, `spojitost`, `limita`, `derivace`, `prubeh`, `pf`, `ui`.

### Signature

```
message = results|v|course_id|groups|ts|nonce
sig     = HMAC-SHA256(ADAPTMATH_LAUNCH_SECRET, message)
```

The word `results` at the start keeps this signature separate from the one used by `/launch`, so a link for one endpoint cannot be used for the other.

Test vector, not for production:

```
secret:  test-secret
message: results|1|64|derivace,limita|1795790000|0123456789abcdef0123456789abcdef
sig:     d305f4f06c82cbf42652cccf4a7d5fbd2f69526d90d47c8286d31370f2a10eaa
```

### Validation

The checks follow `/launch`: all parameters present, signature compared in constant time, format, age of at most 60 seconds, at most 30 seconds in the future, and a nonce that has not been used. The `launch_nonces` table is shared.

A failed check returns 403 without details and the reason goes to the log. A valid signature with an unknown group returns 400.

## 4. Response

```json
{
  "v": 1,
  "course_id": "64",
  "generated_at": 1795790001,
  "students": [
    {
      "pid": "e22fd69a80abb2ff596a5293aaa5b5fc9cf53eb4147e75a14e5dc6d50f64cd2e",
      "answered": 12,
      "mastered": 3,
      "total": 9,
      "last_answer_at": 1795780000
    }
  ]
}
```

- A student appears once they have at least one counted answer in the course.
- `total` counts the categories in the selected groups that have tasks.
- A course without data returns 200 and an empty list.
- The response carries `Cache-Control: no-store`.

## 5. Changes in AdaptMath

1. Add a nullable column `course_id` to `learner_interactions` and fill it from the student session.
2. Add the `/results` endpoint in a new module, `moodle_results.py`.
3. For students from Moodle, reject `reset` and `autopilot` with 403 and ignore a change of `rule` in `target`. Hide these controls on the page together with the starting profile and the link to another student.
4. Keep the demo for team IDs unchanged.

`create_all` does not add columns to an existing table, so the production database needs this before the new version starts:

```sql
ALTER TABLE learner_interactions ADD COLUMN IF NOT EXISTS course_id VARCHAR(18);
CREATE INDEX IF NOT EXISTS ix_learner_interactions_course ON learner_interactions (course_id);
```

Older answers have no course and do not count towards completion. They still count towards mastery.

"Nevím" is stored with an empty `answers` list, which is how it is recognised today.

## 6. Changes in Moodle

1. A new activity module, `mod_adaptmath`, replaces the URL activity. It depends on `local_adaptmath`, which keeps the secrets and the launch, so pseudonyms do not change.
2. The teacher sets the number of tasks for completion and the category groups.
3. A scheduled task requests the results every hour, one request per activity.
4. Moodle calculates the pseudonym of each enrolled student and matches it with the response. Unknown pseudonyms are ignored.
5. Students see their own progress. Teachers see an overview of the course.
6. The module implements the Moodle privacy API, because it stores data about students.

By default Moodle does not let its server request internal addresses. AdaptMath runs on the same server as the Moodle on moodlefim, so the module may need an exception limited to the configured AdaptMath address.

## 7. Known limits

- The browser reports whether an answer is correct, so the number of mastered categories can be forged. This is one reason not to use it for grading.
- Errors in answer checking affect the number of mastered categories. They should be fixed before the pilot.
- One browser holds one AdaptMath session. If a student opens AdaptMath from two courses, new answers count for the course opened last.
- Course IDs are unique only within one Moodle. One AdaptMath instance should therefore serve one Moodle, or the request needs a site identifier.

## 8. Open questions

1. Are the rules in section 2 acceptable, mainly the number 10 and leaving out "Nevím"?
2. Is selecting whole groups enough, or do teachers need single categories?
3. Will test Moodle and main Moodle use the same AdaptMath instance?
4. How long should Moodle keep the results after a course ends?

# Moodle results specification

Status: draft for discussion, 25 December 2026. The AdaptMath part (sections 3 to 5) is implemented in the branch `moodle-connect`. The Moodle part (section 6) is implemented as the activity `mod_adaptmath` 0.2 and tested in a local Moodle 5.3.

## 1. Goal

Moodle shows whether a student has practised in AdaptMath and how far they have progressed.
Moodle requests the data from AdaptMath. AdaptMath never calls Moodle and never learns who a student is.

Moodle receives:

- the number of answered tasks, used for activity completion,
- the number of mastered categories out of those selected for the course,
- the time of the last counted answer.

Moodle does not receive the knowledge estimate P, individual answers, mistakes, confidence or time spent.
The data does not produce a grade.

## 2. Proposed rules

| Topic | Rule |
|---|---|
| Completion | At least 10 answered tasks, or all selected categories mastered. AdaptMath has no more tasks for a student who has mastered them. The teacher can change the number in Moodle, or require mastery of all categories as well. |
| Answered task | Correct and incorrect answers count. "Nevím" and autopilot answers do not. |
| Activity | An activity counts answers to tasks from its category groups and to the prerequisites AdaptMath chose on the way to them. |
| Course | Only answers given after opening AdaptMath from that course count. |
| Moodle sites | Test Moodle and main Moodle share one AdaptMath instance. Each has its own secret. |
| Locking | An activity can stay locked until the student meets the prerequisites from the mask table in AdaptMath. Moodle does not define its own rules. |
| Retention | Moodle keeps the results for the whole semester. |
| Categories | The teacher selects one or more category groups. No selection means all groups. |
| Mastered category | P is at least `mastery_threshold` (0.9 today) and the category has tasks. |

Progress belongs to one course. The pseudonym is derived from the user ID and the course ID, so a student has a separate profile in every course and starts from zero in a new or copied course. AdaptMath cannot link the profiles of one person.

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
sig     = HMAC-SHA256(secret, message)
```

The word `results` at the start keeps this signature separate from the one used by `/launch`, so a link for one endpoint cannot be used for the other.

Test vector, not for production:

```
secret:  test-secret
message: results|1|64|derivace,limita|1795790000|0123456789abcdef0123456789abcdef
sig:     d305f4f06c82cbf42652cccf4a7d5fbd2f69526d90d47c8286d31370f2a10eaa
```

### Several Moodle sites

Course IDs are unique only within one Moodle, so every Moodle has its own secret and AdaptMath recognises the site by the secret that matches the signature. The format of links and requests does not change.

| Variable | Site name |
|---|---|
| `ADAPTMATH_LAUNCH_SECRET` | `default` |
| `ADAPTMATH_LAUNCH_SECRET_KURZY` | `kurzy` |

The suffix is free to choose. A site receives only the results of its own courses. The secrets must differ from each other. The pseudonym keys must differ as well, otherwise two people with the same user ID and course ID on two sites would share one profile.

Results are stored under the site name. The name must not change during a semester, but the secret can.

### Validation

The checks follow `/launch`: all parameters present, signature compared in constant time, format, age of at most 60 seconds, at most 30 seconds in the future, and a nonce that has not been used. The `launch_nonces` table is shared.

A failed check returns 403 without details and the reason goes to the log. A valid signature with an unknown group returns 400.

## 4. Response

```json
{
  "v": 1,
  "course_id": "64",
  "generated_at": 1795790001,
  "categories": ["Limita - VOAL (dosazení)", "Limita - LVL (krácení)"],
  "newcomer_locked": {"needs": ["funkce"], "next": ["ss"]},
  "students": [
    {
      "pid": "e22fd69a80abb2ff596a5293aaa5b5fc9cf53eb4147e75a14e5dc6d50f64cd2e",
      "answered": 12,
      "mastered": 1,
      "total": 2,
      "last_answer_at": 1795780000,
      "locked": null
    }
  ]
}
```

- A student appears once they have at least one counted answer in the course. For the selected groups `answered` can be 0, and `last_answer_at` is then null.
- `locked` is null when the prerequisite mask opens at least one category of the selected groups to the student. Otherwise `needs` lists the groups that the first category still requires, and `next` the groups through which the way there leads now. `newcomer_locked` is the same for a student without answers.
- `answered` counts answers where the category of the task, or the goal for which it was chosen, belongs to the selected groups. A prerequisite can therefore count for two activities.
- `categories` lists the categories in the selected groups that have tasks. Moodle calls them subcategories and shows them on the activity page. `total` is their number.
- A course without data returns 200 and an empty list.
- The response carries `Cache-Control: no-store`.

## 5. Changes in AdaptMath

1. Add nullable columns `site` and `course_id` to `learner_interactions` and fill them from the student session.
2. Add the `/results` endpoint in a new module, `moodle_results.py`.
3. For students from Moodle, ignore a starting profile given in the address, reject `reset` and `autopilot` with 403 and ignore a change of `rule` in `target`. Hide these controls on the page together with the starting profile and the link to another student.
4. Accept an optional parameter `target` in `/launch`, for example `group:limita`. It switches the goal of the student to the activity, and an empty value means the whole curriculum. It is not signed, because the student can change the goal on the page as well.
5. Keep the demo for team IDs unchanged.

`create_all` does not add columns to an existing table, so the production database needs the script `scripts/migrate_add_course.py --commit` before the new version starts. It does the same as:

```sql
ALTER TABLE learner_interactions ADD COLUMN IF NOT EXISTS site VARCHAR(32);
ALTER TABLE learner_interactions ADD COLUMN IF NOT EXISTS course_id VARCHAR(18);
CREATE INDEX IF NOT EXISTS ix_learner_interactions_course ON learner_interactions (site, course_id);
```

Older answers have no course and do not count towards completion. They still count towards mastery.

"Nevím" is stored with an empty `answers` list, which is how it is recognised today.

## 6. Changes in Moodle

1. A new activity module, `mod_adaptmath`, replaces the URL activity. It also contains the launch and the secrets, so it replaces `local_adaptmath` and the administrator installs one plugin. It takes over the settings of the old plugin. Pseudonyms change, so progress from earlier tests is not kept.
2. The teacher sets the number of tasks for completion and the category groups. An activity with one group opens AdaptMath with that goal. With several groups or none it opens the whole curriculum, because AdaptMath supports only one goal.
3. A scheduled task requests the results every hour, one request per activity.
4. Moodle calculates the pseudonym of each enrolled student and matches it with the response. Unknown pseudonyms are ignored.
5. Students see their own progress. Teachers see an overview of all activities in the course with class averages, progress over time and a CSV export. For the course totals Moodle sends one more request with the groups of all activities, so a category used twice is counted once.
6. Moodle stores only the number of answered tasks, mastered and total categories and the time of the last answer. For progress over time it keeps the first three values for each day with a change. It keeps them for the semester and deletes them 30 days after the course end date. The administrator can change the number of days. A course reset and deletion of the activity also remove them.
7. The module implements the Moodle privacy API, because it stores data about students.

By default Moodle does not let its server request internal addresses. AdaptMath runs on the same server as the Moodle on moodlefim, so the administrator may need to turn on the setting for an internal address. The exception covers only the results address.

## 7. Known limits

- The browser reports whether an answer is correct, so the number of mastered categories can be forged. This is one reason not to use it for grading.
- Errors in answer checking affect the number of mastered categories. They should be fixed before the pilot.
- One browser holds one AdaptMath session. If a student opens AdaptMath from two courses, new answers count for the course opened last.
- Courses are expected to be copied for a new semester. If a course is reset and used again, its ID stays the same and AdaptMath still has the earlier answers of returning students.
- A course without an end date keeps the results until it is reset or the activity is deleted.

## 8. Open questions

1. How long should AdaptMath itself keep answers and profiles?

The rules in section 2 were accepted for now on 25 December 2026 and can be revised after the pilot.

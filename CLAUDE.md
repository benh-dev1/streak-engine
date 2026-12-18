# streak-engine

## Project
A reminder and streak engine for a fitness coaching app.

Input: a user's workout plan (days and times) and a log of completed workouts.

Users are in Israel (timezone Asia/Jerusalem), and the week runs Sunday to Saturday.
If a task requires a product assumption not stated in this file, document it explicitly in the PR description.

Output:
1. The next reminder times
2. The current streak (consecutive planned workouts completed)
3. A short message that fits the user's situation (encouragement, reminder, or comeback)

## Constraints
Python 3, standard library only. No external services, APIs, or databases.
All code, comments, and messages are in English.
All code lives in the GitHub repository streak-engine.

## How to run
Install: pip install pytest
Run all tests: pytest
Tests must pass before every commit.

## Structure
streak_engine/ holds all the code, one file per responsibility:
streak.py calculates the streak.
reminders.py calculates the reminder times.

tests/ holds all the tests. Each module in streak_engine/ has a matching test file, for example streak.py and test_streak.py.

## Workflow
Never commit to main. One task, one branch, one PR.
Start each task on a new branch with a name that describes it, for example feature/streak-count.
Write the test first, then the code.
Run pytest until everything is green. Only commit when all tests pass.
Open a PR with a short explanation of what changed and how it was tested, for example: Adds streak reset on missed day. Tested with 3 new tests in test_streak.py.

## Testing rules
Every new function comes with a new test.
Cover edge cases: an empty plan, a skipped day, two workouts on the same day, and anything else that could break the streak or the count.
Never delete, skip, or change a test's expected result to make it pass.
If a test fails, fix the code, not the test.
If an existing test must change because requirements changed, explain why in the PR description and confirm the test still verifies the intended behavior.

## Never
1. Never touch the .github/ folder.
2. You can't and are not allowed to add external libraries, only allowed to use the standard library.
3. You are not allowed to change files that are not related to the current task .
4. Don't put secrets ,api keys or any key or any password inside the code or text.
5. never write lines of code that are not necessary for the code.

## Fix loop
1. Firstly run the test again to see that it’s not a random fail.
2. Read the full error message to understand which tests fail and why.
3. Finding inside the code the cause of it.
4. Fix the code and not the test.
5. Run the tests again.
6. If everything comes back green you can commit and write pr.
7. If not come back green go back to step 2 ,but if the same fix failed 3 times stop repeating the same fix and try a different approach.

## When stuck
1. after the tests failed 10 times, you re-write the function or Failed segments with a different approach and return to step 5 in the fix loop.
2. If the tests fail 5 more times you re-write the entire file that the problem came from.
For example : if reminders.py fails you re-write it, not all files.
3. If after another 7 tests you got failed you stop the loop and write me what test failed, what you tried every step and what you think the problem is.
4. After every new write all the tests that pass before it have to pass again.
5. Never try to hide bugs or change tests just for the code to pass.

## Style 
1. Short function with names that explain what they are doing.
2. Every commit has a short message that describes what changed.
 Each message starts with a verb, like a command, for example: Fix reminder time bug, or Add streak reset on missed day.
 3. 3. Fail loudly and clearly on invalid input instead of failing silently (for example, raise a TypeError or ValueError if a datetime is passed where a date is expected).

## Done
A task is done only when all of the following conditions are met together. None of them is optional.
1. Every test passes locally. No tests are deleted, skipped, or weakened to make them pass.
2. New tests cover the new feature or fix. For a bug fix, the new test must fail before the fix and pass after it.
3. All changes are on a separate branch, never on main, with a clean commit and an open pull request.
4. All CI checks in GitHub Actions on the pull request pass.
5. Run an independent review in a fresh `claude -p` session that reads only the git diff and the task description (not the implementer's summary). If the reviewer finds a bug, missing edge case, or unstated assumption, return to the Fix loop before merging.
6. Once all local tests, CI checks, and the independent review pass, merge the pull request to main.
7. Write a brief summary of what is new, what changed, what was checked, and how many attempts it took.
8. Once all of the above is complete, stop.
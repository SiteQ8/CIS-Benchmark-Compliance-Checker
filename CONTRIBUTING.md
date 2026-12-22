# Contributing

The most useful contribution is another check. Each one needs:

- its number and title as they stand in a named version of the benchmark
- a rule that can be read in one line
- a fix that is safe to print
- a test

Open an issue first if the check needs a new dependency or changes how the score is calculated. Run `python3 -m pytest` before you open a pull request, and try the check on a real Ubuntu machine as well.

Reports of a wrong verdict are just as welcome. Say which Ubuntu version it is and what the setting was.

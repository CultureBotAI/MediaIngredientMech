# Publication reader for a bounded successor

Issue #2157 covers only the direct adoption path in #2158. This opt-in
loader pairs the original native publisher with the separately captured
bounded successor. It selects both implementations locally. An endpoint
cannot select an implementation by naming a different path or version.

The publisher reopens the completed source, verifies its proof copies and
checks the exact implementation alongside the original publication guard.
The new reader keeps the existing review, application and release boundaries.
The original publisher and the currently prepared December source stay
on their captured revisions.

Run the tests in `tests/test_bounded_publication.py` in the same Python
3.13 and CLAW environment as the ordinary publisher tests. The full test
creates temporary Git repositories, prepares and applies synthetic records,
builds canonical mapping files, applies the separately reviewed synthetic
publication and reopens it under a fresh capture. It must still require
ordinary release review. No release asset is published.

Use on the nested December hierarchy requires its own qualification and
original input checks. No installed command selects this reader by default.

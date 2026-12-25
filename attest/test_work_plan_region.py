#!/usr/bin/env python3
"""Work-plan generated-region suffix guard (issue #250).

Run: python3 -I attest/test_work_plan_region.py

Standard library only -- no forge access, no re-render, nothing simulated. This
module reads the bytes of `WORK_PLAN.md` and nothing else.

Why this exists
---------------
The generated region of `WORK_PLAN.md` (between `<!-- guide:plan-body:start -->`
and `<!-- guide:plan-body:end -->`) is compared byte-for-byte against the Guide
role's `render_plan_body()`. A hand-written token inside it -- e.g. a trailing
`*(held)*` on a bullet, which re-appeared nine times in PR #249 -- forces a
no-op churn PR on every Guide pass, and until now no check saw it: the Guide
regenerates the region from live forge state, so the token survives until a
human notices the diff noise.

What it checks
--------------
Every bullet line inside the marker region that ends in an italic parenthesised
tag `*(word)*` must be one `render_plan_body()` actually emits: `curated`,
`architect`, `hermit` or `held`, or a held PR's `held: <reason>` (allowlist,
not a grep for one known-bad token -- the next invented token is caught too).
The reason is PR-body free text flattened to one line, so it may itself hold
parentheses, e.g. `*(held: blocked by #12 (see #9))*`; only its shape is
checked (non-empty), never its content. Suffixes outside the region are prose,
not generated output, and are ignored; a missing marker is a clear failure
rather than a silent pass, since a moved or deleted marker would otherwise
disable the whole guard.
"""
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

WORK_PLAN = os.path.join(REPO, "WORK_PLAN.md")

START_MARKER = "<!-- guide:plan-body:start -->"
END_MARKER = "<!-- guide:plan-body:end -->"

# The only italic bullet suffixes `render_plan_body()` (.loom/roles/guide.md)
# emits; anything else in the generated region is a hand-edit that will churn
# the next Guide pass. A held Approved / Operator Attention PR row instead
# carries a reason, ` *(held: <reason>)*` from approved_hold_suffix(); that
# form is matched by HELD_REASON rather than the word set.
ALLOWED_SUFFIXES = {"curated", "architect", "hermit", "held"}

# The `held: <reason>` tag: a non-empty, single-line reason.
# approved_hold_suffix() never emits `held:` with nothing after it -- an empty
# reason degrades to the bare ` *(held)*` instead.
HELD_REASON = re.compile(r"held: \S.*")

# A bullet line whose trailing text is an italic parenthesised tag, e.g.
# `- **#12**: title *(curated)*`. Trailing whitespace tolerated; the tag must
# sit at end of line -- `*(curated)*` mid-sentence is prose, not the generated
# format. The captured text is greedy and may hold parentheses, because a held
# reason can (`*(held: blocked by #12 (see #9))*`); the greedy `.*` anchors on
# the last `*(`, so `*(curated)* *(held)*` captures `held`.
_BULLET_SUFFIX = re.compile(r"^- .*\*\((.+)\)\*\s*$")


class MissingMarkerError(ValueError):
    """One of the two plan-body markers is absent from WORK_PLAN.md."""


def _is_emitted_suffix(tag):
    return tag in ALLOWED_SUFFIXES or HELD_REASON.fullmatch(tag) is not None


def check_file(text):
    """Violations (human-readable strings) for one WORK_PLAN.md content string.

    Raises MissingMarkerError if either marker is missing, so a moved or
    deleted marker cannot silently disable the guard.
    """
    start = text.find(START_MARKER)
    if start == -1:
        raise MissingMarkerError(
            "no start marker %s found -- the generated region cannot be delimited"
            % START_MARKER
        )
    region_start = start + len(START_MARKER)
    end = text.find(END_MARKER, region_start)
    if end == -1:
        raise MissingMarkerError(
            "no end marker %s after the start marker -- the generated region is unterminated"
            % END_MARKER
        )
    region = text[region_start:end]
    first_line = text.count("\n", 0, region_start) + 1
    violations = []
    for offset, line in enumerate(region.splitlines()):
        match = _BULLET_SUFFIX.match(line)
        if match and not _is_emitted_suffix(match.group(1)):
            violations.append(
                "WORK_PLAN.md:%d: bullet suffix *(%s)* is not allowlisted; "
                "accepted grammar: %s, held: <non-empty reason> -- %s"
                % (
                    first_line + offset,
                    match.group(1),
                    ", ".join(sorted(ALLOWED_SUFFIXES)),
                    line.strip(),
                )
            )
    return violations


def _fixture(body):
    """A WORK_PLAN.md-shaped document with `body` as the generated region."""
    return (
        "# Work Plan\n"
        "\n"
        "Prioritized roadmap from current GitHub label state.\n"
        "\n"
        + START_MARKER
        + "\n"
        + body
        + "\n"
        + END_MARKER
        + "\n"
        "| Issues open | 5 |\n"
    )


class TestRegionExtraction(unittest.TestCase):
    def test_violation_reports_whole_file_line_number(self):
        # Header (1) + blank (2) + intro (3) + blank (4) + start marker (5):
        # the offending bullet is line 6 of the document.
        text = _fixture("- **#1**: x *(urgent)*")
        violations = check_file(text)
        self.assertEqual(1, len(violations))
        self.assertTrue(violations[0].startswith("WORK_PLAN.md:6:"), violations[0])

    def test_missing_start_marker_is_a_clear_failure(self):
        text = _fixture("- **#1**: title").replace(START_MARKER + "\n", "")
        with self.assertRaises(MissingMarkerError) as ctx:
            check_file(text)
        self.assertIn("start marker", str(ctx.exception))

    def test_missing_end_marker_is_a_clear_failure(self):
        text = _fixture("- **#1**: title").replace("\n" + END_MARKER, "")
        with self.assertRaises(MissingMarkerError) as ctx:
            check_file(text)
        self.assertIn("end marker", str(ctx.exception))


class TestSuffixGuard(unittest.TestCase):
    def test_current_committed_work_plan_passes(self):
        with open(WORK_PLAN, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(START_MARKER, text)
        self.assertIn(END_MARKER, text)
        self.assertEqual([], check_file(text))

    def test_held_suffix_passes(self):
        text = _fixture("- **#1**: x *(held)*")
        self.assertEqual([], check_file(text))

    def test_held_with_reason_passes(self):
        text = _fixture("- **#1**: y *(held: champion merge-risk hold)*")
        self.assertEqual([], check_file(text))

    def test_held_with_parenthesised_reason_passes(self):
        text = _fixture("- **#2**: z *(held: blocked by #12 (see #9))*")
        self.assertEqual([], check_file(text))

    def test_unknown_suffix_with_parentheses_fails(self):
        # The discriminator for the test above: a parenthesised tag is now
        # matched and judged, not silently skipped.
        text = _fixture("- **#2**: z *(urgent (see #9))*")
        violations = check_file(text)
        self.assertEqual(1, len(violations))
        self.assertIn("*(urgent (see #9))*", violations[0])

    def test_held_after_role_tag_passes(self):
        text = _fixture(
            "- **#1**: a *(curated)* *(held)*\n"
            "- **#2**: b *(hermit)* *(held)*\n"
            "- **#3**: c *(curated)* *(held: champion merge-risk hold)*"
        )
        self.assertEqual([], check_file(text))

    def test_held_with_empty_reason_fails(self):
        for tag in ("*(held:)*", "*(held: )*"):
            with self.subTest(tag=tag):
                violations = check_file(_fixture("- **#1**: x " + tag))
                self.assertEqual(1, len(violations))
                self.assertIn(tag, violations[0])
                self.assertIn("held: <non-empty reason>", violations[0])

    def test_any_unknown_suffix_fails(self):
        text = _fixture("- **#2**: y *(urgent)*")
        violations = check_file(text)
        self.assertEqual(1, len(violations))
        self.assertIn("*(urgent)*", violations[0])

    def test_all_allowlisted_suffixes_pass(self):
        text = _fixture(
            "- **#1**: a *(curated)*\n"
            "- **#2**: b *(architect)*\n"
            "- **#3**: c *(hermit)*\n"
            "- **#4**: d *(held)*"
        )
        self.assertEqual([], check_file(text))

    def test_suffix_outside_markers_is_ignored(self):
        text = (
            "# Work Plan\n"
            + START_MARKER
            + "\n- **#1**: a *(curated)*\n"
            + END_MARKER
            + "\n"
            "## Notes\n\n"
            "- **#9**: hand-written note *(urgent)*\n"
        )
        self.assertEqual([], check_file(text))

    def test_prose_held_mention_inside_region_is_not_flagged(self):
        text = _fixture(
            "- **#4**: merge risk (held) for operator decision\n"
            "- **#5**: status *(urgent)* until a human reviews it"
        )
        self.assertEqual([], check_file(text))


if __name__ == "__main__":
    unittest.main(verbosity=2)

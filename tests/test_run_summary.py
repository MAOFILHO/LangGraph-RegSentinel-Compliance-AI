"""The run summary must not call critic reviews 'revisions'."""
import contextlib
import io
import unittest

from run_regsentinel import display_report


class RunSummaryTest(unittest.TestCase):
    def test_summary_separates_critic_reviews_from_rewrites(self):
        # Critic approved the first draft: one review, no rewrite.
        state = {"final_report": "# Report", "revision_count": 1, "rewrite_count": 0}

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            display_report(state)
        text = out.getvalue()

        self.assertIn("critic reviews : 1", text)
        self.assertIn("rewrites run   : 0", text)
        self.assertNotIn("revisions run", text)

    def test_unapproved_report_opens_with_a_not_approved_banner(self):
        # Critic rejected all 3 reviews: the pipeline stopped at its limit.
        state = {"final_report": "# Report", "revision_count": 3, "rewrite_count": 2,
                 "quality_passed": False}

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            display_report(state)
        first_line = out.getvalue().strip().splitlines()[0]

        self.assertIn("NOT APPROVED", first_line)

    def test_approved_report_has_no_banner(self):
        state = {"final_report": "# Report", "revision_count": 1, "rewrite_count": 0,
                 "quality_passed": True}

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            display_report(state)

        self.assertNotIn("NOT APPROVED", out.getvalue())


if __name__ == "__main__":
    unittest.main()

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


if __name__ == "__main__":
    unittest.main()

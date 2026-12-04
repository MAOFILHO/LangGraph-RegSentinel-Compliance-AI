"""The pipeline counts critic reviews and refiner rewrites separately."""
import unittest
from unittest import mock

from langchain_core.messages import AIMessage

from run_regsentinel import run_pipeline


class FakeLLM:
    """Stands in for OpenAI. Replies depend on which pipeline step is asking."""

    def __init__(self, critic_replies, draft="# Draft report", rewrite="# Draft report",
                 aml_findings="# Draft report"):
        self.critic_replies = list(critic_replies)
        self.draft = draft
        self.rewrite = rewrite
        self.aml_findings = aml_findings
        self.rewrite_requests = []

    def invoke(self, messages):
        system, user = messages[0].content, messages[1].content
        if "reviewing a draft" in system:
            return AIMessage(content=self.critic_replies.pop(0))
        if "Rewrite ONLY" in system:
            self.rewrite_requests.append(user)
            return AIMessage(content=self.rewrite)
        if "BSA/AML red flags" in system:
            return AIMessage(content=self.aml_findings)
        return AIMessage(content=self.draft)


def fake_search(query, k=2):
    return [{"regulation_id": "BSA_CTR", "excerpt": "CTR threshold is $10,000."}]


class CriticLoopTest(unittest.TestCase):
    def run_with_critic(self, *critic_replies, **llm_replies):
        self.llm = FakeLLM(critic_replies, **llm_replies)
        with mock.patch("src.nodes.llm", self.llm), \
             mock.patch("src.nodes.search_regulations", fake_search):
            return run_pipeline(thread_id=self.id())

    def test_rewrite_is_given_the_source_findings_as_evidence(self):
        self.run_with_critic(
            "Point 1 fails: add more evidence.", "PASS",
            aml_findings="FFT-C006 | structuring | six deposits | T-5001, T-5002",
        )

        self.assertIn("FFT-C006 | structuring | six deposits | T-5001, T-5002",
                      self.llm.rewrite_requests[0])

    def test_rewrite_citing_an_unknown_event_id_is_discarded(self):
        draft = "# Report\nSoD breach: AE-2008."
        state = self.run_with_critic(
            "Point 1 fails: add more evidence.", "PASS",
            draft=draft, rewrite="# Report\nSoD breach: AE-2008, AE-9999.",
        )

        self.assertEqual(state["final_report"], draft)

    def test_rewrite_citing_an_unknown_transaction_id_is_discarded(self):
        draft = "# Report\nStructuring: T-5001."
        state = self.run_with_critic(
            "Point 1 fails: add more evidence.", "PASS",
            draft=draft, rewrite="# Report\nStructuring: T-5001, T-9999.",
        )

        self.assertEqual(state["final_report"], draft)

    def test_one_rejection_means_two_reviews_and_one_rewrite(self):
        state = self.run_with_critic("Point 1 fails: a finding has no txn_id.", "PASS")

        self.assertTrue(state["quality_passed"])
        self.assertEqual(state["revision_count"], 2)
        self.assertEqual(state["rewrite_count"], 1)


if __name__ == "__main__":
    unittest.main()

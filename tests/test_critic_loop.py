"""The pipeline counts critic reviews and refiner rewrites separately."""
import unittest
from unittest import mock

from langchain_core.messages import AIMessage

from run_regsentinel import run_pipeline


class FakeLLM:
    """Stands in for OpenAI. The critic rejects the first draft, then approves."""

    def __init__(self, critic_replies):
        self.critic_replies = list(critic_replies)

    def invoke(self, messages):
        system = messages[0].content
        if "reviewing a draft" in system:
            return AIMessage(content=self.critic_replies.pop(0))
        return AIMessage(content="# Draft report")


def fake_search(query, k=2):
    return [{"regulation_id": "BSA_CTR", "excerpt": "CTR threshold is $10,000."}]


class CriticLoopTest(unittest.TestCase):
    def run_with_critic(self, *critic_replies):
        with mock.patch("src.nodes.llm", FakeLLM(critic_replies)), \
             mock.patch("src.nodes.search_regulations", fake_search):
            return run_pipeline(thread_id=self.id())

    def test_one_rejection_means_two_reviews_and_one_rewrite(self):
        state = self.run_with_critic("Point 1 fails: a finding has no txn_id.", "PASS")

        self.assertTrue(state["quality_passed"])
        self.assertEqual(state["revision_count"], 2)
        self.assertEqual(state["rewrite_count"], 1)


if __name__ == "__main__":
    unittest.main()

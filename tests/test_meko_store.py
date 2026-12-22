import base64
import unittest

from upsolve_memory.meko_store import MekoMemoryStore, _parse_result


class FakeRunner:
    def __init__(self):
        self.calls = []

    def __call__(self, tool, arguments):
        self.calls.append((tool, arguments))
        if tool == "conversation_create":
            return {"id": "conv-1"}
        if tool == "datapack_list":
            return [{"datapack_id": "dp-1",
                     "datapack_name": "meko_default_datapack"}]
        if tool == "memory_add":
            return {"id": f"mem-{len(self.calls)}"}
        if tool == "memory_search":
            return [{"id": "mem-1",
                     "text": "[upsolve-memory family=inclusive_endpoints] "
                             "touching merges"}]
        if tool == "knowledgebase_search":
            if "knapsack" in arguments["query"]:
                return {"results": [{"id": "kb-1",
                        "chunk_text": "[upsolve-memory "
                        "family=knapsack_item_reuse] iterate in reverse"}]}
            return {"results": []}
        if tool == "memory_get_all":
            return {"promoted_memories": [{"id": "mem-9",
                    "data": "[upsolve-memory family=dp_base_case] "
                            "dp[0]=1 empty state"}]}
        if tool == "artifact_put":
            return {"content_hash": "abc123"}
        if tool == "artifact_get":
            return {"content_base64":
                    base64.b64encode(b"def solve(): pass").decode()}
        return {"ok": True}


class MekoStoreTest(unittest.TestCase):
    def setUp(self):
        self.runner = FakeRunner()
        self.store = MekoMemoryStore(datapack_id="dp-1",
                                     runner=self.runner)

    def test_conversation_and_datapack(self):
        self.assertEqual(self.store.conversation_create("t"), "conv-1")
        packs = self.store.datapack_list()
        self.assertEqual(packs[0]["datapack_name"], "meko_default_datapack")
        # datapack_id is attached to calls that accept it
        self.assertEqual(self.runner.calls[-1][1]["datapack_id"], "dp-1")

    def test_memory_add_promote_search_round_trip(self):
        mid = self.store.memory_add("touching merges",
                                    ("inclusive_endpoints",), "reviewer")
        add_args = self.runner.calls[-1][1]
        self.assertIn("family=inclusive_endpoints", add_args["text"])
        self.store.memory_promote([mid])
        self.assertTrue(self.store.memories[0].shared)
        hits = self.store.memory_search("interval endpoints")
        self.assertEqual(hits[0].tags, ("inclusive_endpoints",))
        self.assertEqual(hits[0].text, "touching merges")

    def test_context_search_parses_memory_bucket(self):
        ctx = self.store.context_search("knapsack capacity")
        self.assertEqual(ctx["memories"][0].tags, ("knapsack_item_reuse",))
        self.assertEqual(ctx["source"], "knowledgebase_search")
        self.assertGreater(ctx["slice_tokens"], 0)

    def test_context_search_preload_fallback(self):
        ctx = self.store.context_search("dp empty state")
        self.assertEqual(ctx["source"], "preload_promoted_fallback")
        self.assertEqual(ctx["memories"][0].tags, ("dp_base_case",))

    def test_artifact_round_trip(self):
        digest = self.store.artifact_put("solution/x.py", "def solve(): pass")
        self.assertEqual(digest, "abc123")
        self.assertEqual(self.store.artifact_get("solution/x.py"),
                         "def solve(): pass")

    def test_call_counts_track_quota(self):
        self.store.memory_add("a", ("dp_base_case",), "reviewer")
        self.store.memory_add("b", ("dp_base_case",), "reviewer")
        self.assertEqual(self.store.call_counts["memory_add"], 2)
        self.assertEqual(self.store.call_counts["conversation_create"], 1)

    def test_parse_result_unwraps_mcp_content(self):
        payload = _parse_result(
            '{"content": [{"type": "text", "text": "{\\"id\\": \\"x\\"}"}],'
            ' "isError": false}')
        self.assertEqual(payload, {"id": "x"})


if __name__ == "__main__":
    unittest.main()

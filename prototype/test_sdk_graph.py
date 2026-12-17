"""Integration-shaped test using the real SDK formatter/graph, mock BAND delivery."""
import asyncio
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from patchrelay import Model, NAMES, decode, graph_factory_for

try:
    from band.runtime.formatters import format_current_inputs
    from band.adapters import LangGraphAdapter
except ImportError:
    format_current_inputs = None


@unittest.skipIf(format_current_inputs is None, "Install BAND SDK to run graph test")
class SDKGraphTest(unittest.TestCase):
    def test_graph_handoffs_with_real_formatter(self):
        async def test():
            pending = [("human-id", "planner-id", "@planner START REPAIR", "User")]
            ids = {r: r + "-id" for r in NAMES}
            role_by_id = {v: k for k, v in ids.items()}
            stages = []
            for _ in range(10):
                sender, target, content, kind = pending.pop(0)
                if target == "human-id":
                    self.assertEqual(decode(content)["status"], "APPROVED_SIMULATION")
                    self.assertEqual(stages, ["PLAN", "IMPLEMENTED", "REWORK", "IMPLEMENTED", "REVIEWED", "FINAL"])
                    return
                role = role_by_id[target]
                class Send:
                    name = "band_send_message"
                    async def ainvoke(self, data):
                        stages.append(decode(data["content"])["stage"])
                        pending.append((target, data["mentions"][0], data["content"], "Agent"))
                class Decline:
                    name = "band_no_reply"
                    async def ainvoke(self, data):
                        raise AssertionError(data)
                factory = graph_factory_for(role, Model(role, False), ids)
                # Construct the actual SDK adapter, then exercise the actual graph with mocked tools.
                adapter = LangGraphAdapter(graph_factory=factory)
                graph = adapter.graph_factory([Send(), Decline()])
                msg = SimpleNamespace(id="msg-"+str(len(stages)), sender_id=sender,
                                      sender_name=sender, sender_type=kind,
                                      created_at=datetime.now(timezone.utc), content=content)
                await graph.ainvoke({"messages":[("user", format_current_inputs([msg]))]},
                                    config={"configurable":{"thread_id":"test-room"}})
            self.fail("Correction workflow failed to terminate")
        asyncio.run(test())


if __name__ == "__main__":
    unittest.main()

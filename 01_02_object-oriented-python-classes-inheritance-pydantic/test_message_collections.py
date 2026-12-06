import unittest
from message_collections import count_by_role, latest_messages, make_history, topic_tags_in_order


class CollectionsTests(unittest.TestCase):
    def test_latest_preserves_order_and_length(self):
        messages = [{"role": "user", "content": str(n)} for n in range(4)]
        self.assertEqual([m["content"] for m in latest_messages(messages, 2)], ["2", "3"])
        self.assertEqual(len(messages), 4)

    def test_latest_is_shallow_copy_sharing_message_dicts(self):
        messages = [{"role": "user", "content": "A17"}, {"role": "agent", "content": "It was shipped yesterday."}]
        recent = latest_messages(messages, 2)
        self.assertIsNot(recent, messages)
        self.assertIs(recent[0], messages[0])
        recent[0]["content"] = "B42"
        self.assertEqual(messages[0]["content"], "B42")
        self.assertEqual(latest_messages([], 2), [])

    def test_limit_must_be_positive(self):
        with self.assertRaises(ValueError):
            latest_messages([], 0)

    def test_topic_tags_remove_duplicates_without_losing_order(self):
        self.assertEqual(topic_tags_in_order(["b", "a", "b", "c", "a"]), ["b", "a", "c"])
        self.assertEqual(topic_tags_in_order([]), [])

    def test_role_counts_and_tuples(self):
        messages = [{"role": "user", "content": "hello"}, {"role": "agent", "content": "hi"},
                    {"role": "user", "content": "bye"}]
        self.assertEqual(count_by_role(messages), {"user": 2, "agent": 1})
        self.assertEqual(make_history(messages, 1), [("user", "bye")])


if __name__ == "__main__":
    unittest.main()

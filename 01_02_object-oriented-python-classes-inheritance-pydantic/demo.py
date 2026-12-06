from message_collections import count_by_role, make_history, topic_tags_in_order

messages = [
    {"role": "user", "content": "Where is my order?"},
    {"role": "agent", "content": "What is your order number?"},
    {"role": "user", "content": "A17"},
    {"role": "agent", "content": "It was shipped yesterday."},
]
topic_tags = ["user-question", "order-status", "order-status", "shipping"]
print("Recent messages:", make_history(messages))
print("Role counts:", count_by_role(messages))
print("Unique topic tags:", topic_tags_in_order(topic_tags))

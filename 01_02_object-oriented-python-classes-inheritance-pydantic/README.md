# Lists, Dicts, Sets & Tuples: The Backbone of Every AI App

This lesson introduces to use Python collections to prepare a short conversation history, count message roles, and remove repeated topic tags.

## Choose a collection for the job

| Type | Example | Use in this lesson | Important behavior |
|---|---|---|---|
| List | `["user-question", "order-status", "order-status"]` | Ordered messages and topic tags | Mutable; retains duplicates and supports positional indexing. |
| Dictionary | `{"role": "user", "content": "A17"}` | Named message fields and role counts | Mutable; keys are unique and hashable. Insertion order is preserved. |
| Set | `{"user-question", "order-status"}` | Track tags already seen | Mutable; unique, hashable elements; do not rely on iteration order. |
| Tuple | `("user", "A17")` | A fixed role/content pair | Immutable container; its elements can themselves be mutable. |

A dictionary maps keys to values; a set holds unique values. Both require hashable keys or elements. A tuple is ordered, but unlike a list you cannot replace an element in place. An immutable tuple is hashable only if its elements are hashable.

## Keep recent conversation messages

The demo stores each message as a dictionary with `role` and `content` in an ordered list. `latest_messages(messages, 3)` returns the last three in their existing order. `messages[-3:]` makes a **shallow copy of the list**: changing the new list does not change the original list, but both lists still refer to the same message dictionaries. A zero or negative limit raises `ValueError`.

`make_history` turns those dictionaries into `(role, content)` tuples. With the four sample messages, it produces:

```text
[('agent', 'What is your order number?'), ('user', 'A17'), ('agent', 'It was shipped yesterday.')]
```

A tuple is useful for a fixed pair; the surrounding list keeps the conversation in sequence. This example assumes every message contains both fields. Validate external data before calling it.

## Count roles with a dictionary

`count_by_role` reads each message's `role` and uses `counts.get(role, 0) + 1`. The default zero handles the first occurrence; later occurrences increment the existing count. The four demo messages produce `{'user': 2, 'agent': 2}`.

## Remove duplicates without losing order

The demo tags each message with a topic. `topic_tags_in_order` uses a set for membership checks and a list for the ordered result. Each new tag is added to both. A repeated tag is skipped. Given `['user-question', 'order-status', 'order-status', 'shipping']`, the result is `['user-question', 'order-status', 'shipping']`.

A set alone removes duplicates, but its iteration order is not a contract for the original sequence. If order matters, retain it explicitly. The example expects string tags; unhashable elements cannot be placed in a set.

## Build a list or produce values as needed

A list comprehension stores every result in a list:

```python
message_lengths = [len(message) for message in messages]
```

A generator expression produces each result as the program asks for it:

```python
message_lengths = (len(message) for message in messages)
```

Use the list when you need to index or reuse all the results. Use the generator when you can process the values one at a time, especially for a large input, because it does not store the whole result list in memory. A generator is consumed as you iterate over it.

## Interview questions

- **Basic: How do lists, tuples, sets, and dictionaries differ, and when would you use each?**

  A list is an ordered, changeable sequence that allows duplicates, so it fits a conversation history. A tuple is ordered, but you cannot replace its elements, so it fits a fixed pair like role and content. A set stores unique hashable items and checks membership quickly, so it fits IDs you have already seen. A dictionary maps keys to values, so it fits named fields and counts. Choose based on how you need to store and access the data.

- **Intermediate: Why can a tuple be a dictionary key when a list can't? And can every tuple be a key?**

  A dictionary finds each key by its hash, so a key's hash must never change. A list can change, so Python refuses to hash it. A tuple's elements cannot be replaced, so a tuple of strings works as a key. But a tuple is hashable only if every element inside it is hashable:

  ```python
  {("user", "A17"): 1}     # works
  {["user", "A17"]: 1}     # TypeError: unhashable type: 'list'
  hash(("user", ["A17"]))  # TypeError: unhashable type: 'list'
  ```

  The same rule applies to set elements. To use a set as a key, use a `frozenset`.

- **Advanced: This code creates a chat history for each of three users, then appends `"hi"` to the first one. What does the list look like, and why?**

  ```python
  histories = [[]] * 3
  histories[0].append("hi")
  print(histories)  # [['hi'], ['hi'], ['hi']]
  ```

  Multiplying a list repeats references, not copies, so all three slots point to the same inner list. As with the shallow copy from slicing, the outer list is new but the objects inside are shared. A list comprehension creates a new empty list on each pass:

  ```python
  histories = [[] for _ in range(3)]
  histories[0].append("hi")
  print(histories)  # [['hi'], [], []]
  ```

  `dict.fromkeys(users, [])` has the same trap: every key shares one list.

## Run and test

Requires Python 3.9 or newer and no third-party packages.

```bash
python demo.py
python -m unittest -v
```

Try adding another message and a repeated topic tag. Predict the recent history, counts, and unique topic tags before running the demo.

References: Python data structures [https://docs.python.org/3/tutorial/datastructures.html]; Python built-in types [https://docs.python.org/3/library/stdtypes.html]; Python Functional Programming HOWTO [https://docs.python.org/3/howto/functional.html].

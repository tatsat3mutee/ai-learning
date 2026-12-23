import hashlib, json
# region cache
def key(question, customer, docs_version, prompt_version, model):
    parts = [" ".join(question.lower().split()), customer, docs_version, prompt_version, model]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:10]

base = dict(question="What is my renewal price?", customer="acme", docs_version="v41", prompt_version="p7", model="m1")
print("same question, extra spaces: ", key(**base) == key(**{**base, "question": "what is  my renewal price?"}))
print("another customer:            ", key(**base) == key(**{**base, "customer": "zenith"}))
print("a document was edited:       ", key(**base) == key(**{**base, "docs_version": "v42"}))
# endregion

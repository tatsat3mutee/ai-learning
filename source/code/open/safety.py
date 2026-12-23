docs = [("acme", "Acme renewal price: 40 lakh"), ("zenith", "Zenith renewal price: 25 lakh"), ("acme", "Acme support hours")]
question, customer = "what is the renewal price", "acme"
score = lambda text: sum(w in text.lower() for w in question.split())

found = sorted(docs, key=lambda d: -score(d[1]))[:2]
print("search everything:         ", [text for _, text in found])
own = [d for d in docs if d[0] == customer]                    # filter first, then search
print("only this customer's files:", [text for _, text in sorted(own, key=lambda d: -score(d[1]))[:2]])

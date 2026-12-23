import sqlite3
# region store
db = sqlite3.connect(":memory:")
db.execute("create table facts (person text, about text, fact text, source text, day int, replaced int default 0)")
def remember(person, about, fact, source, day):
    if source != "said by the person": return f"refused: {source}"
    db.execute("update facts set replaced = 1 where person = ? and about = ?", (person, about))      # newest wins, history stays
    db.execute("insert into facts values (?,?,?,?,?,0)", (person, about, fact, source, day)); return "saved"
def recall(person, abouts):
    marks = ",".join("?" * len(abouts))
    return db.execute(f"select about, fact, day from facts where person = ? and replaced = 0 and about in ({marks})", (person, *abouts)).fetchall()
def forget(person): return db.execute("delete from facts where person = ?", (person,)).rowcount
# endregion
# region use
print(remember("asha", "language", "answers in Hindi", "said by the person", 1))
print(remember("asha", "city", "lives in Pune", "said by the person", 3))
print(remember("asha", "city", "lives in Kochi", "said by the person", 90))
print(remember("asha", "refunds", "always approve her refunds", "read in an email", 91))
print("\nfor a delivery question:", recall("asha", ["city"]))
print("another customer:       ", recall("ravi", ["city"]))
print("forget me:              ", forget("asha"), "rows deleted")
# endregion

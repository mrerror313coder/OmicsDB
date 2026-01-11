import os
from pymongo import MongoClient

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/omicsdb")

mc = MongoClient(MONGODB_URI)
 db = mc.get_default_database()
 raw = db.get_collection("raw_logs")

sample1 = {
    "query": "BRCA1",
    "payload": {"sequences": ["ATGCGTACGTAGCTAG", "acgtnnnnn"]},
}

sample2 = {
    "query": "TP53",
    "payload": {"data": [{"id": "TP53-1", "sequence": "ATGCATGC"}, {"id": "TP53-2", "sequence": "GGCCGGCC"}]},
}

print("Inserting sample logs into MongoDB:")
res1 = raw.insert_one(sample1)
print("Inserted", res1.inserted_id)
res2 = raw.insert_one(sample2)
print("Inserted", res2.inserted_id)
print("Done.")

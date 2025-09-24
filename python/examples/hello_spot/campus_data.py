import chromadb

# Connect to ChromaDB (creates ./chroma_db if it doesn't exist)
client = chromadb.PersistentClient(path="./chroma_db")

# Create or get a collection called "campus_facts"
collection = client.get_or_create_collection("campus_facts")

# Campus data
campus_data = {
    "campus": "Virginia State University",
    "founded": "Founded in 1882, VSU is one of the nation's first state-supported HBCUs and one of Virginia’s two land-grant universities.",
    "location": "VSU is located in Ettrick/Petersburg, about 20 minutes south of Richmond, Virginia.",
    "mascot": "The Trojans. VSU athletic teams compete in NCAA Division II and are members of the CIAA.",
    "president": "Dr. Makola M. Abdullah has served as president of VSU since 2016.",
    "fun_fact": "Spot is the honorary campus dog of VSU!",
    "dining": "VSU has two cafeterias: Jones Dining Hall and Gateway. Rumor is Gateway’s chicken nuggets are better—Spot can never decide!",
    "culture": "VSU is an HBCU with vibrant student life—Greek life and the Caribbean Student Association throw the best parties on campus.",
    "creator": "Spot’s creator, Albert, brought him to life. Spot is so happy to be alive and serve the campus community!",
    "points_of_pride": "VSU is a top-ranked HBCU in Virginia and in the top 12% ‘bang-for-your-buck’ schools in the Southeast.",
    "history": "Originally chartered as Virginia Normal and Collegiate Institute in 1882, it later became Virginia State University in 1979.",
    "cafeteria": "VSU has two cafeterias: Jones Dining Hall and Gateway. Rumor is Gateway’s chicken nuggets are better—Spot can never decide!"
}

# Add each fact to ChromaDB
for key, value in campus_data.items():
    collection.add(
        documents=[value],
        metadatas=[{"category": key}],
        ids=[key]
    )

print("Campus data loaded into ChromaDB!")
query = "Where is the campus located?"
results = collection.query(query_texts=[query], n_results=1)
print(results)

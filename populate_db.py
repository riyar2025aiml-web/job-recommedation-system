import json
import pymongo
from config import MONGO_URI

def populate():
    try:
        client = pymongo.MongoClient(MONGO_URI)
        db = client['alumni_database']
        
        # Clear existing data (optional, but good for testing)
        db['profiles'].delete_many({})
        db['jobs'].delete_many({})
        
        # Load profiles
        with open('profiles.json', 'r') as f:
            profiles = json.load(f)
            db['profiles'].insert_many(profiles)
            print(f"Inserted {len(profiles)} profiles.")
            
        # Load jobs
        with open('jobs.json', 'r') as f:
            jobs = json.load(f)
            db['jobs'].insert_many(jobs)
            print(f"Inserted {len(jobs)} jobs.")
            
        print("Database populated successfully!")
        client.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    populate()

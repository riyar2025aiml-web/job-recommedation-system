import json
import mongomock
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import LabelEncoder

# 1. Setup Mock Database
client = mongomock.MongoClient()
db = client['alumni_database']

# 2. Populate Mock Database with Sample Data
print("Populating mock database...")
with open('profiles.json', 'r') as f:
    profiles_data = json.load(f)
    db['profiles'].insert_many(profiles_data)

with open('jobs.json', 'r') as f:
    jobs_data = json.load(f)
    db['jobs'].insert_many(jobs_data)

# 3. Fetch Data from Mock DB
users = list(db['profiles'].find({}, {"_id": 0, "name": 1, "skills": 1, "bio": 1, "location": 1, "experience": 1}))
jobs = list(db['jobs'].find({}, {"_id": 0, "title": 1, "required_skills": 1, "experience_required": 1, "company": 1, "location": 1, "description": 1}))

# 4. Recommendation Logic (extracted from AIjobrecommendation.py)
print("Training recommendation model...")
job_texts, job_labels = [], []
for job in jobs:
    skills = job.get("required_skills", "")
    experience_required = str(job.get("experience_required", "0"))
    if skills:
        job_texts.append(skills + " " + experience_required)
        job_labels.append(job.get("title", "Unknown"))

if not job_texts:
    print("Error: No valid jobs found!")
    exit(1)

vectorizer = TfidfVectorizer(stop_words="english", min_df=1)
X_train = vectorizer.fit_transform(job_texts)
label_encoder = LabelEncoder()
y_train = label_encoder.fit_transform(job_labels)

model = MultinomialNB()
model.fit(X_train, y_train)

def recommend_jobs(user):
    user_skills = user.get("skills", "")
    if isinstance(user_skills, list):
        user_skills = " ".join(user_skills)
    user_bio = user.get("bio", "").strip()
    user_experience = user.get("experience", 0)
    
    user_text = user_skills + " " + user_bio
    X_test = vectorizer.transform([user_text])
    predicted_label = model.predict(X_test)[0]
    recommended_job_title = label_encoder.inverse_transform([predicted_label])[0]
    
    for job in jobs:
        job_experience_numeric = int(job.get("experience_required", "0") or 0)
        if job["title"] == recommended_job_title and job_experience_numeric <= user_experience:
            return job
    return None

print("\n--- Job Recommendations ---\n")
for user in users:
    recommended_job = recommend_jobs(user)
    if recommended_job:
        print(f"✅ Recommended for {user['name']}:")
        print(f"   Job: {recommended_job['title']} at {recommended_job['company']}")
        print(f"   Location: {recommended_job['location']}")
        print(f"   Description: {recommended_job['description']}\n")
    else:
        print(f"❌ No suitable jobs found for {user['name']}.\n")

client.close()

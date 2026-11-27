"""
Seed script: populate the jobs table with 20 realistic demo job listings
and generate FAISS embeddings for each.

Usage:
    cd backend
    python scripts/seed_jobs.py

All companies are fictional. All records are labelled source="DEMO".
Never present this data as verified real job vacancies.
"""
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.init_db import init_db
from app.models.job import Job
from app.services.embedding_service import get_embedding_service
from app.services.vector_store import rebuild_vector_store_from_db

SAMPLE_JOBS = [
    {
        "title": "Python Developer Intern",
        "company": "Nexvara Technologies",
        "location": "Bengaluru, Karnataka",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "REST APIs", "Git", "SQL", "FastAPI"],
        "preferred_skills": ["Docker", "Redis", "PostgreSQL"],
        "description": (
            "Nexvara Technologies is looking for a Python Developer Intern to join our "
            "backend engineering team. You will build and maintain REST APIs using FastAPI, "
            "write unit tests, and contribute to our microservices architecture. "
            "You will work closely with senior engineers in an Agile environment. "
            "This role involves database design, API integration, and code reviews. "
            "Requirements: Python 3.9+, understanding of HTTP and REST, SQL basics, Git version control."
        ),
    },
    {
        "title": "AI/ML Intern",
        "company": "DeepSpark AI",
        "location": "Hyderabad, Telangana",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "Machine Learning", "Scikit-learn", "NumPy", "Pandas"],
        "preferred_skills": ["TensorFlow", "PyTorch", "Matplotlib", "Jupyter"],
        "description": (
            "DeepSpark AI is seeking an enthusiastic AI/ML Intern to work on real-world "
            "machine learning projects. You will preprocess datasets, train classification "
            "and regression models, evaluate model performance, and present findings. "
            "You will gain exposure to end-to-end ML pipelines in a fast-paced startup. "
            "Required: Python programming, ML fundamentals, basic statistics, NumPy/Pandas."
        ),
    },
    {
        "title": "Machine Learning Engineer",
        "company": "Cognitrix Labs",
        "location": "Bengaluru, Karnataka",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "Machine Learning", "PyTorch", "TensorFlow", "SQL", "Docker"],
        "preferred_skills": ["MLflow", "Kubernetes", "AWS", "Feature Engineering", "A/B Testing"],
        "description": (
            "Cognitrix Labs is hiring a Machine Learning Engineer to design, train, and "
            "deploy production ML models. You will own the full ML lifecycle from data "
            "exploration to model serving. Responsibilities include feature engineering, "
            "hyperparameter tuning, model monitoring, and collaborating with product teams. "
            "Requirements: 2+ years ML engineering experience, PyTorch or TensorFlow, "
            "SQL, Docker, familiarity with MLOps practices."
        ),
    },
    {
        "title": "LLM Engineer Intern",
        "company": "Promptwise AI",
        "location": "Remote",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "Large Language Models", "Prompt Engineering", "REST APIs"],
        "preferred_skills": ["LangChain", "LlamaIndex", "FAISS", "OpenAI API", "Gemini API"],
        "description": (
            "Promptwise AI is building the next generation of LLM-powered applications. "
            "As an LLM Engineer Intern, you will design prompts, build retrieval-augmented "
            "generation (RAG) pipelines, evaluate LLM outputs, and integrate AI capabilities "
            "into our products. You will work with cutting-edge models and open-source LLM "
            "frameworks. Requirements: Python proficiency, familiarity with LLMs and prompt "
            "engineering, REST API knowledge."
        ),
    },
    {
        "title": "Backend Developer",
        "company": "Stackify Solutions",
        "location": "Pune, Maharashtra",
        "experience_level": "junior",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Git", "REST APIs"],
        "preferred_skills": ["Redis", "Celery", "AWS", "CI/CD", "SQLAlchemy"],
        "description": (
            "Stackify Solutions is looking for a Junior Backend Developer to build scalable "
            "web services. You will design REST APIs using FastAPI, work with PostgreSQL "
            "databases, deploy using Docker, and participate in code reviews. "
            "This role involves close collaboration with frontend engineers and DevOps. "
            "Requirements: Python, FastAPI or Flask/Django, PostgreSQL, Docker basics, "
            "understanding of software design principles."
        ),
    },
    {
        "title": "Java Backend Developer",
        "company": "Meridian Systems",
        "location": "Chennai, Tamil Nadu",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Java", "Spring Boot", "MySQL", "REST APIs", "Git", "Microservices"],
        "preferred_skills": ["Kafka", "Docker", "Kubernetes", "Redis", "AWS"],
        "description": (
            "Meridian Systems requires a Java Backend Developer with 2+ years of experience "
            "to build enterprise microservices. You will design Spring Boot services, "
            "integrate with MySQL databases, write unit and integration tests, and optimize "
            "API performance. Experience with event-driven architecture using Kafka is a plus. "
            "Requirements: Core Java, Spring Boot, REST APIs, SQL, Microservices patterns."
        ),
    },
    {
        "title": "FastAPI Developer",
        "company": "Apexflow Tech",
        "location": "Remote",
        "experience_level": "junior",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "FastAPI", "SQLAlchemy", "Pydantic", "REST APIs"],
        "preferred_skills": ["PostgreSQL", "Docker", "JWT Authentication", "Alembic"],
        "description": (
            "Apexflow Tech is seeking a FastAPI Developer to build high-performance backend "
            "services for our SaaS platform. You will implement CRUD APIs, database migrations "
            "with Alembic, JWT authentication, and write Pytest-based tests. "
            "The role requires clean, well-documented code and familiarity with async Python. "
            "Requirements: Python async/await, FastAPI, Pydantic, SQLAlchemy."
        ),
    },
    {
        "title": "NLP Engineer",
        "company": "Linguex AI",
        "location": "Bengaluru, Karnataka",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "NLP", "Transformers", "Hugging Face", "PyTorch", "SQL"],
        "preferred_skills": ["spaCy", "NLTK", "BERT", "Sentence Transformers", "FAISS"],
        "description": (
            "Linguex AI is hiring an NLP Engineer to build intelligent text processing systems. "
            "You will fine-tune Transformer models, build text classification and entity "
            "recognition pipelines, evaluate model quality, and deploy NLP services. "
            "Experience with Hugging Face Transformers and semantic search is valuable. "
            "Requirements: Python, NLP fundamentals, Transformers library, PyTorch."
        ),
    },
    {
        "title": "Data Science Intern",
        "company": "Analytiq Research",
        "location": "Mumbai, Maharashtra",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "Pandas", "NumPy", "Matplotlib", "Statistics", "SQL"],
        "preferred_skills": ["Scikit-learn", "Seaborn", "Tableau", "Jupyter Notebooks"],
        "description": (
            "Analytiq Research is seeking a Data Science Intern to assist in data analysis, "
            "visualization, and predictive modelling projects. You will clean and explore "
            "datasets, build visualizations, assist in building ML models, and present "
            "insights to stakeholders. This is an excellent opportunity for final-year "
            "students or fresh graduates. Requirements: Python, Pandas, SQL, statistics fundamentals."
        ),
    },
    {
        "title": "Generative AI Engineer",
        "company": "Synthara AI",
        "location": "Bengaluru, Karnataka",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "Generative AI", "LLMs", "RAG", "Embeddings", "FastAPI"],
        "preferred_skills": ["LangChain", "FAISS", "Pinecone", "OpenAI API", "Gemini API", "Docker"],
        "description": (
            "Synthara AI is building production-grade generative AI applications. As a "
            "Generative AI Engineer, you will design RAG pipelines, work with embedding "
            "models, build LLM-powered APIs, and evaluate AI output quality. "
            "You will prototype new AI features, optimize prompts, and work with vector "
            "databases. Requirements: Python, LLM API experience, embeddings, RAG patterns, "
            "FastAPI or similar."
        ),
    },
    {
        "title": "Full Stack Developer Intern",
        "company": "Bright Code Labs",
        "location": "Delhi, NCR",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["React", "TypeScript", "Node.js", "REST APIs", "Git"],
        "preferred_skills": ["Tailwind CSS", "PostgreSQL", "Docker", "GraphQL"],
        "description": (
            "Bright Code Labs is looking for a Full Stack Developer Intern to build modern "
            "web applications. You will develop React components, integrate REST APIs, "
            "implement backend routes in Node.js, and write clean TypeScript code. "
            "Requirements: React, TypeScript basics, REST API consumption, Git workflow."
        ),
    },
    {
        "title": "DevOps Engineer",
        "company": "Cloudrift Infrastructure",
        "location": "Remote",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Docker", "Kubernetes", "CI/CD", "Linux", "Python", "AWS"],
        "preferred_skills": ["Terraform", "Ansible", "Prometheus", "Grafana", "Jenkins"],
        "description": (
            "Cloudrift Infrastructure is hiring a DevOps Engineer to automate and scale "
            "our cloud infrastructure. You will manage Kubernetes clusters, build CI/CD "
            "pipelines, monitor services, and ensure high availability. "
            "Requirements: Docker, Kubernetes, CI/CD tools (GitHub Actions / Jenkins), "
            "AWS fundamentals, Python scripting."
        ),
    },
    {
        "title": "Computer Vision Engineer Intern",
        "company": "Visionex AI",
        "location": "Hyderabad, Telangana",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "OpenCV", "Deep Learning", "PyTorch", "NumPy"],
        "preferred_skills": ["YOLO", "TensorFlow", "Image Segmentation", "CUDA"],
        "description": (
            "Visionex AI is seeking a Computer Vision Engineer Intern to work on image "
            "recognition and object detection projects. You will preprocess image datasets, "
            "train CNN models, evaluate detection performance, and optimize inference. "
            "Requirements: Python, OpenCV basics, deep learning fundamentals, PyTorch."
        ),
    },
    {
        "title": "Data Engineer",
        "company": "Datapulse Analytics",
        "location": "Bengaluru, Karnataka",
        "experience_level": "junior",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "SQL", "Apache Spark", "ETL", "PostgreSQL", "Airflow"],
        "preferred_skills": ["AWS S3", "Redshift", "dbt", "Kafka", "Docker"],
        "description": (
            "Datapulse Analytics is looking for a Data Engineer to design and maintain "
            "scalable data pipelines. You will build ETL workflows, optimize SQL queries, "
            "manage data lake infrastructure, and ensure data quality. "
            "Requirements: Python, SQL, ETL experience, Apache Airflow or similar scheduler."
        ),
    },
    {
        "title": "React Frontend Developer",
        "company": "PixelForge Studio",
        "location": "Remote",
        "experience_level": "junior",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["React", "TypeScript", "Tailwind CSS", "REST APIs", "Git"],
        "preferred_skills": ["Redux", "React Query", "Vite", "Testing Library", "Figma"],
        "description": (
            "PixelForge Studio is hiring a React Frontend Developer to build beautiful, "
            "responsive web interfaces. You will implement component libraries, integrate "
            "backend APIs, write unit tests, and collaborate with designers. "
            "Requirements: React, TypeScript, CSS/Tailwind, REST API integration, Git."
        ),
    },
    {
        "title": "AI Research Intern",
        "company": "NeuroLab Research",
        "location": "Bengaluru, Karnataka",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "Machine Learning", "Research", "PyTorch", "Mathematics"],
        "preferred_skills": ["arXiv literature review", "Jupyter", "CUDA", "Transformers"],
        "description": (
            "NeuroLab Research is seeking an AI Research Intern to contribute to cutting-edge "
            "ML research projects. You will implement research papers, run experiments, "
            "analyze results, and contribute to internal reports. "
            "Strong mathematical foundations (linear algebra, probability, calculus) are essential. "
            "Requirements: Python, PyTorch, understanding of deep learning architectures, "
            "ability to read and implement research papers."
        ),
    },
    {
        "title": "Backend Engineer (Python + AWS)",
        "company": "Omnivault Cloud",
        "location": "Pune, Maharashtra",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "AWS", "FastAPI", "PostgreSQL", "Docker", "REST APIs"],
        "preferred_skills": ["Lambda", "DynamoDB", "SQS", "Terraform", "Redis"],
        "description": (
            "Omnivault Cloud is hiring a Backend Engineer with AWS expertise to build "
            "cloud-native backend services. You will design serverless and containerised "
            "architectures, manage RDS databases, implement event-driven workflows with SQS, "
            "and ensure security and performance. "
            "Requirements: Python, AWS core services, FastAPI, PostgreSQL, Docker."
        ),
    },
    {
        "title": "NLP/LLM Intern",
        "company": "TextMind AI",
        "location": "Remote",
        "experience_level": "intern",
        "employment_type": "internship",
        "application_url": None,
        "required_skills": ["Python", "NLP", "Hugging Face", "Transformers", "Sentence Transformers"],
        "preferred_skills": ["FAISS", "LangChain", "Fine-tuning", "Embeddings", "RAG"],
        "description": (
            "TextMind AI is building intelligent document understanding systems. "
            "As an NLP/LLM Intern, you will work on text embedding, semantic search, "
            "question answering, and document summarization pipelines. "
            "You will experiment with Hugging Face models and open-source LLM tooling. "
            "Requirements: Python, NLP basics, Hugging Face Transformers, text embeddings."
        ),
    },
    {
        "title": "Software Engineer — Python (SDE-1)",
        "company": "Veritas Platforms",
        "location": "Bengaluru, Karnataka",
        "experience_level": "junior",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "Data Structures", "Algorithms", "SQL", "Git", "REST APIs"],
        "preferred_skills": ["FastAPI", "PostgreSQL", "Redis", "Docker", "System Design"],
        "description": (
            "Veritas Platforms is seeking an SDE-1 (Python) to join our core platform team. "
            "You will design and implement backend features, write clean and tested code, "
            "participate in design reviews, and contribute to technical documentation. "
            "Strong computer science fundamentals and Python proficiency are required. "
            "Requirements: Python, DSA, SQL, Git, REST API design principles."
        ),
    },
    {
        "title": "Recommendation Systems Engineer",
        "company": "Personyx AI",
        "location": "Remote",
        "experience_level": "mid",
        "employment_type": "full-time",
        "application_url": None,
        "required_skills": ["Python", "Machine Learning", "Embeddings", "FAISS", "SQL", "FastAPI"],
        "preferred_skills": ["Collaborative Filtering", "PyTorch", "Sentence Transformers", "Redis", "Kafka"],
        "description": (
            "Personyx AI builds personalisation engines for e-commerce and content platforms. "
            "You will design and deploy recommendation models, build vector search pipelines "
            "using FAISS or Pinecone, evaluate ranking quality using NDCG/MRR, and serve "
            "recommendations at low latency. "
            "Requirements: Python, ML, vector embeddings, similarity search, SQL, REST APIs."
        ),
    },
]


def seed():
    db = SessionLocal()
    try:
        init_db()
        existing = db.query(Job).count()
        if existing > 0:
            print(f"Database already contains {existing} jobs. Skipping seed.")
            print("To re-seed, delete minihire.db and run again.")
            return

        emb_svc = get_embedding_service()
        print(f"Generating embeddings with model: {emb_svc._model_name}")

        inserted = 0
        for job_data in SAMPLE_JOBS:
            req = job_data["required_skills"]
            pref = job_data["preferred_skills"]
            desc = job_data["description"]

            # Build embedding text: title + description + skills
            embed_text = (
                f"{job_data['title']} at {job_data['company']}. "
                f"Location: {job_data['location']}. "
                f"Required skills: {', '.join(req)}. "
                f"Preferred skills: {', '.join(pref)}. "
                f"{desc}"
            )

            embedding = emb_svc.embed(embed_text)

            job = Job(
                title=job_data["title"],
                company=job_data["company"],
                location=job_data["location"],
                description=desc,
                required_skills_json=json.dumps(req),
                preferred_skills_json=json.dumps(pref),
                experience_level=job_data["experience_level"],
                employment_type=job_data["employment_type"],
                application_url=job_data["application_url"],
                source="DEMO",
                embedding_json=json.dumps(embedding.tolist()),
            )
            db.add(job)
            inserted += 1
            print(f"  [{inserted:02d}] {job_data['title']} @ {job_data['company']}")

        db.commit()
        print(f"\nDone! Seeded {inserted} sample jobs.")

        # Rebuild FAISS index
        rebuild_vector_store_from_db(db)
        from app.services.vector_store import get_vector_store
        store = get_vector_store()
        print(f"FAISS index ready with {store.size} vectors.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()

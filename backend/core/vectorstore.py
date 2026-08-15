"""
vectorstore.py
Handles all ChromaDB operations: adding, querying, and deleting
a user's portfolio projects.
"""

try:
    __import__('pysqlite3')
    import sys
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass

import chromadb
import uuid


class PortfolioStore:
    def __init__(self, persist_directory="chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(name="portfolio")

    def add_project(self, techstack: str, link: str):
        self.collection.add(
            documents=[techstack],
            metadatas=[{"link": link}],
            ids=[str(uuid.uuid4())]
        )

    def add_projects_bulk(self, projects: list[dict]):
        if not projects:
            return
        documents = [p["techstack"] for p in projects]
        metadatas = [{"link": p["link"]} for p in projects]
        ids = [str(uuid.uuid4()) for _ in projects]
        self.collection.add(documents=documents, metadatas=metadatas, ids=ids)

    def query_links(self, skills: list[str], n_results: int = 2, max_distance: float = 1.3):
        if self.collection.count() == 0:
            return []

        query_text = ", ".join(skills)
        fetch_count = min(n_results * 3, self.collection.count())
        results = self.collection.query(
            query_texts=[query_text],
            n_results=fetch_count,
            include=["metadatas", "distances"]
        )

        links = []
        if results["metadatas"] and results["metadatas"][0]:
            for meta, distance in zip(results["metadatas"][0], results["distances"][0]):
                if distance > max_distance:
                    continue
                link = meta.get("link", "").strip()
                if link:
                    links.append(link)
                if len(links) >= n_results:
                    break
        return links

    def query_links_with_techstack(self, skills: list[str], n_results: int = 2, max_distance: float = 1.3):
        """
        Same as query_links, but also returns each matched project's
        techstack so downstream agents can ground their claims in
        verified facts instead of assuming from the job posting.
        """
        if self.collection.count() == 0:
            return []

        query_text = ", ".join(skills)
        fetch_count = min(n_results * 3, self.collection.count())
        results = self.collection.query(
            query_texts=[query_text],
            n_results=fetch_count,
            include=["metadatas", "documents", "distances"]
        )

        matches = []
        if results["metadatas"] and results["metadatas"][0]:
            for doc, meta, distance in zip(
                results["documents"][0], results["metadatas"][0], results["distances"][0]
            ):
                if distance > max_distance:
                    continue
                link = meta.get("link", "").strip()
                if link:
                    matches.append({"link": link, "techstack": doc})
                if len(matches) >= n_results:
                    break
        return matches
    
    def get_all_projects(self):
        data = self.collection.get()
        projects = []
        for doc, meta, id_ in zip(data["documents"], data["metadatas"], data["ids"]):
            projects.append({"id": id_, "techstack": doc, "link": meta["link"]})
        return projects

    def delete_project(self, project_id: str):
        self.collection.delete(ids=[project_id])

    def clear_all(self):
        self.client.delete_collection("portfolio")
        self.collection = self.client.get_or_create_collection(name="portfolio")

    def is_empty(self):
        return self.collection.count() == 0
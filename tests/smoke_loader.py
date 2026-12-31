from enterprise_knowledge_assistant.ingestion.loader import load_documents


documents = load_documents()

print("Total documents:", len(documents))

for doc in documents:
    print("File type:", doc.metadata["file_type"])
    print("Page number:", doc.metadata["page_number"])
    print("Title:", doc.metadata["title"])
    print("Document ID:", doc.metadata["document_id"])
    print("Version:", doc.metadata["version"])
    print("Characters:", len(doc.page_content))
    print("-" * 40)
    print("Version ID:", doc.metadata["document_version_id"])
    print("File hash:", doc.metadata["file_hash"])

assert len(doc.metadata["file_hash"]) == 64
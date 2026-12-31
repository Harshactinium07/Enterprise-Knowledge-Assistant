import json

from enterprise_knowledge_assistant.ingestion.extractors import (
    extract_pdf,
    extract_docx
)
from enterprise_knowledge_assistant.ingestion.fingerprint import (
    calculate_file_hash
)
from langchain_core.documents import Document
from enterprise_knowledge_assistant.config import settings


def load_documents() -> list[Document]:

    with open(settings.manifest_path, "r", encoding="utf-8") as file:
        manifest = json.load(file)

    documents = []
    seen_versions = {}

    for entry in manifest["documents"]:

        file_path = (
            settings.manifest_path.parent / entry["path"]
        ).resolve()

        # Validate file path
        if not file_path.is_relative_to(settings.data_dir.resolve()):
            raise ValueError(f"Invalid document path: {file_path}")

        if file_path.suffix.lower() not in [".txt", ".md", ".pdf", ".docx"]:
            raise ValueError(f"Unsupported file type: {file_path}")

        # Hashing and duplicate detection
        file_hash = calculate_file_hash(file_path)

        version_id = (
            f"{entry['document_id']}:v{entry['version']}"
        )

        entry_metadata = {
            key: value
            for key, value in entry.items()
            if key != "path"
        }

        fingerprint = (file_hash, entry_metadata)

        if version_id in seen_versions:

            if seen_versions[version_id] == fingerprint:
                continue

            raise ValueError(
                f"Conflicting document version: {version_id}"
            )

        seen_versions[version_id] = fingerprint

        # Document metadata
        metadata = {
            "source": entry["path"],
            "document_id": entry["document_id"],
            "version": entry["version"],
            "title": entry["title"],
            "department": entry["department"],
            "effective_date": entry["effective_date"],
            "allowed_roles": entry["allowed_roles"],
            "is_current": entry["is_current"],
            "classification": entry["classification"],
            "document_version_id": version_id,
            "file_hash": file_hash
        }

        # Text extraction
        extension = file_path.suffix.lower()

        if extension in [".txt", ".md"]:

            sections = [
                (None, file_path.read_text(encoding="utf-8"))
            ]

        elif extension == ".pdf":

            sections = extract_pdf(file_path)

        elif extension == ".docx":

            sections = [(None, extract_docx(file_path))]

        else:

            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        if not sections or not any(
            text.strip() for _, text in sections
        ):
            raise ValueError(f"No text extracted: {file_path}")

        for page_number, content in sections:

            if not content.strip():
                continue

            document = Document(
                page_content=content,
                metadata={
                    **metadata,
                    "page_number": page_number,
                    "file_type": extension
                }
            )

            documents.append(document)

    return documents
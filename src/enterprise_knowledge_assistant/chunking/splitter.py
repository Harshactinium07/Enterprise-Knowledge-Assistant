from uuid import uuid5, NAMESPACE_URL

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from enterprise_knowledge_assistant.config import settings


def chunk_documents(documents: list[Document]) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
        add_start_index=True
    )

    all_chunks = []

    for document in documents:

        chunks = splitter.split_documents([document])

        for index, chunk in enumerate(chunks):

            identifier = (
                f"{chunk.metadata['document_version_id']}:"
                f"{chunk.metadata['file_hash']}:"
                f"{chunk.metadata['page_number']}:"
                f"recursive:{settings.chunk_size}:"
                f"{settings.chunk_overlap}:{index}:"
                f"{chunk.page_content}"
            )

            chunk_id = str(uuid5(NAMESPACE_URL, identifier))

            chunk.id = chunk_id
            chunk.metadata["chunk_id"] = chunk_id
            chunk.metadata["chunk_index"] = index

            all_chunks.append(chunk)

    return all_chunks
import cocoindex
import cocoindex.targets.chromadb as coco_chromadb


@cocoindex.flow_def(name="DocsToChromaDB")
def docs_to_chromadb(flow_builder: cocoindex.FlowBuilder, data_scope: cocoindex.DataScope):
    # 1. Source
    data_scope["documents"] = flow_builder.add_source(
        cocoindex.sources.LocalFile(path="data/docs", included_patterns=["*.md", "*.txt"])
    )

    # 2. Collector for rows going into ChromaDB
    doc_embeddings = data_scope.add_collector()

    with data_scope["documents"].row() as doc:
        # 3. Chunking
        doc["chunks"] = doc["content"].transform(
            cocoindex.functions.SplitRecursively(),
            chunk_size=1200,
            chunk_overlap=150,
        )

        with doc["chunks"].row() as chunk:
            # 4. Embedding
            chunk["embedding"] = chunk["text"].transform(
                cocoindex.functions.SentenceTransformerEmbed(
                    model="sentence-transformers/all-MiniLM-L6-v2"
                )
            )

            # Single string PK for ChromaDB (avoids composite key issues)
            chunk_id = f"{doc['filename']}::{chunk['location']}"

            # 5. Collect output record
            doc_embeddings.collect(
                id=chunk_id,
                filename=doc["filename"],
                location=str(chunk["location"]),
                text=chunk["text"],
                embedding=chunk["embedding"],
            )

    # 6. Export to local persistent ChromaDB (SQLite-backed)
    doc_embeddings.export(
        "doc_embeddings",
        coco_chromadb.ChromaDB(
            collection_name="rag_doc_chunks",
            client_type=coco_chromadb.ClientType.PERSISTENT,
            path="./chromadb_data",
            document_field="text",
        ),
        primary_key_fields=["id"],
        vector_indexes=[
            cocoindex.VectorIndexDef(
                field_name="embedding",
                metric=cocoindex.VectorSimilarityMetric.COSINE_SIMILARITY,
            )
        ],
    )

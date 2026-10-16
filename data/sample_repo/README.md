# FastRetriever: Multimodal Embedding & Retrieval Engine

FastRetriever is a high performance vector retrieval and multimodal indexing pipeline designed for AI video understanding and semantic search.

## Installation

```bash
pip install -r requirements.txt
```

## Quickstart

```bash
python src/cli.py index --data ./vectors.bin
python src/cli.py search --query "neural embeddings"
```

## Features

- Sub-millisecond approximate nearest neighbor retrieval
- Deterministic quantization and cache management
- Full compatibility with Python 3.12+

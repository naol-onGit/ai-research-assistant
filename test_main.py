import pytest
from main import get_pdf_files

def test_get_pdf_files(tmp_path):

    (tmp_path/ "paper.pdf").touch()
    (tmp_path/ "download.pdf").touch()
    (tmp_path/ "AI in Clinical Diagnostics Research Paper.pdf").touch()
    (tmp_path/ "renewable_energy_research_paper_docx_draft.txt").touch()

    result = get_pdf_files(tmp_path)
    assert len(result) == 3
    assert {file.name for file in result} == {
        "paper.pdf",
        "download.pdf",
        "AI in Clinical Diagnostics Research Paper.pdf"
    }

def test_get_pdf_files_empty_folder(tmp_path):
    result = get_pdf_files(tmp_path)

    assert result == []

import csv
from main import export_inventory

def test_export_inventory_writes_correct_data(tmp_path):
    # create a sample PDF file
    pdf1 = tmp_path / "paper.pdf"
    pdf2 = tmp_path / "report.pdf"

    pdf1.write_bytes(b"12345")
    pdf2.write_bytes(b"1234567890")

    output_file = tmp_path / "inventory.csv" 

    export_inventory([pdf1, pdf2], output_file)

    with open(output_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    assert reader.fieldnames == ["filename", "extension", "size_bytes", "size_kb",]
    assert len(rows) == 2

    assert rows[0]["filename"] == "paper.pdf"
    assert rows[0]["extension"] == ".pdf"
    assert int(rows[0]["size_bytes"]) == 5
    assert float(rows[0]["size_kb"]) == 5 / 1024

    assert rows[1]["filename"] == "report.pdf"
    assert int(rows[1]["size_bytes"]) == 10

def test_export_inventory_empty_list(tmp_path):
    output_file = tmp_path / "empty_inventory.csv"

    export_inventory([], output_file)

    with open(output_file, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

        assert reader.fieldnames == [
            "filename",
            "extension",
            "size_bytes",
            "size_kb",
        ]
        assert rows == []

import csv
import pymupdf as pymu

from main import (get_pdf_files, export_inventory, extract_text_from_pdf)

def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    with pymu.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Artifical intelligence helps researchers.")
        doc.save(pdf_path)

    result = extract_text_from_pdf(pdf_path)
    assert "Artifical intelligence helps researchers." in result

def test_extract_text_from_pdf_empty_pdf(tmp_path):
    pdf_path = tmp_path / "blank.pdf"

    with pymu.open() as doc:
        doc.new_page()
        doc.save(pdf_path)

    result = extract_text_from_pdf(pdf_path)
    assert result == ""
    

from main import save_extracted_text_to_file

def test_save_extracted_text(tmp_path):
    output_path = tmp_path / "output.txt"
    sample_text = "Artificial intelligence helps researchers."

    save_extracted_text_to_file(sample_text, output_path)
    assert output_path.exists() 
    assert output_path.read_text(encoding="utf-8") == sample_text

def test_save_extracted_text_unicode(tmp_path):
    output_path = tmp_path / "paper.txt"
    sample_text = "Research paper: AI and coding"

    save_extracted_text_to_file(sample_text, output_path)
    assert output_path.read_text(encoding="utf-8") == sample_text

from main import process_pdfs

def test_process_pdfs_creates_text_files(tmp_path):
    input_folder = tmp_path / "research_papers"
    output_folder = tmp_path / "extracted_text"

    input_folder.mkdir()
    pdf_path = input_folder / "sample.pdf"

    with pymu.open() as doc:
        page = doc.new_page()
        page.insert_text((72, 72), "Batch processing works.")
        doc.save(pdf_path)

    process_pdfs(input_folder, output_folder)

    output_file = output_folder / "sample.txt"
    assert output_file.exists()
    assert "Batch processing works." in output_file.read_text(encoding="utf-8")

from main import chunk_text

def test_chunk_text():
    text = "ABCDEFGHIJKL"
    result = chunk_text(text, chunk_size=5, overlap=2)

    assert result == ["ABCDE", "DEFGH", "GHIJK", "JKL"]

def test_chunk_text_without_overlap():
    text = "ABCDEFGHIJ"

    result = chunk_text(text, chunk_size=4, overlap=0)

    assert result == ["ABCD", "EFGH", "IJ"]

def test_chunk_text_empty_string():
    text = ""
    result = chunk_text(text, chunk_size=3, overlap=1)

    assert result == []

def test_chunk_text_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("Hello world", chunk_size=0, overlap=0)

def test_chunk_text_invald_overlap():
    with pytest.raises(ValueError):
        chunk_text("Hello world", chunk_size=5, overlap=5)
        chunk_text("Hello world", chunk_size=5, overlap=-2) # Added this statement inorder to test for negative values

from main import create_chunk_records

def test_create_chunk_records_returns_correct_metadata():
    text = "ABCDEFGHIJ"

    records = create_chunk_records(
        text,
        source_filename="research.pdf",
        chunk_size=5,
        overlap=0,
    )

    assert len(records) == 2

    assert records[0] == {
        "source": "research.pdf",
        "chunk_index": 1,
        "text": "ABCDE",
    }

    assert records[1] == {
        "source": "research.pdf",
        "chunk_index": 2,
        "text": "FGHIJ",
    }


def test_create_chunk_records_uses_overlapping_chunks():
    text = "ABCDEFGHIJ"

    records = create_chunk_records(
        text,
        source_filename="research.pdf",
        chunk_size=6,
        overlap=2,
    )

    assert records[0]["text"] == "ABCDEF"
    assert records[1]["text"] == "EFGHIJ"


def test_create_chunk_records_uses_sequential_indices():
    text = "ABCDEFGHIJKLMNO"

    records = create_chunk_records(
        text,
        source_filename="research.pdf",
        chunk_size=5,
        overlap=0,
    )

    assert [record["chunk_index"] for record in records] == [1, 2, 3]


def test_create_chunk_records_handles_empty_text():
    records = create_chunk_records(
        "",
        source_filename="empty.pdf",
        chunk_size=5,
        overlap=0,
    )

    assert records == []


def test_create_chunk_records_preserves_source_filename():
    records = create_chunk_records(
        "Hello world",
        source_filename="AI Research Paper.pdf",
        chunk_size=20,
        overlap=0,
    )

    assert records[0]["source"] == "AI Research Paper.pdf"

from main import process_pdf_into_chunks

def test_process_pdf_into_chunks_return_chunk_records(tmp_path):
    pdf_path = tmp_path / "research.pdf"

    doc = pymu.open()
    page = doc.new_page()
    page.insert_text((50, 50),  "Artificial intelligence supports scientific research. "
        "Machine learning helps researchers discover patterns.")
    doc.save(pdf_path)
    doc.close()

    records = process_pdf_into_chunks(pdf_path, chunk_size=50, overlap=10)
    assert len(records) > 0
    assert records[0]["source"] == "research.pdf"
    assert records[0]["chunk_index"] == 1
    assert records[0]["text"] != " "

def test_process_pdf_into_chunks_preserves_chunk_indices(tmp_path):
    pdf_path = tmp_path / "research.pdf"

    doc = pymu.open()
    page = doc.new_page()
    page.insert_text(
        (50, 50),
        "A" * 200
    )
    doc.save(pdf_path)
    doc.close()

    records = process_pdf_into_chunks(
        pdf_path,
        chunk_size=50,
        overlap=10,
    )

    expected_indices = list(range(1, len(records) + 1))

    assert [record["chunk_index"] for record in records] == expected_indices


def test_process_pdf_into_chunks_handles_empty_pdf(tmp_path):
    pdf_path = tmp_path / "empty.pdf"

    doc = pymu.open()
    doc.new_page()
    doc.save(pdf_path)
    doc.close()

    records = process_pdf_into_chunks(pdf_path)

    assert records == []

import json
from main import save_chunk_records

def test_save_chunk_records_writes_correct_data(tmp_path):
    records = [
        {"source": "research.pdf",
         "chunk_index": 1,
         "text": "AI supports scientific research.",}
    ]

    output_file = tmp_path / "chunks.json"

    save_chunk_records(records, output_file)
    assert output_file.exists()

    with open(output_file, "r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert saved_records == records

def test_save_chunk_records_preserves_all_fields(tmp_path):
    records = [
        {
            "source": "AI_Paper.pdf",
            "chunk_index": 3,
            "text": "Machine learning helps researchers.",
        }
    ]

    output_file = tmp_path / "chunks.json"
    save_chunk_records(records, output_file)

    with open(output_file, "r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert saved_records[0]["source"] == "AI_Paper.pdf"
    assert saved_records[0]["chunk_index"] == 3
    assert saved_records[0]["text"] == ("Machine learning helps researchers.")

def test_save_chunk_records_creates_missing_directory(tmp_path):
    records = [
        {
            "source": "research.pdf",
            "chunk_index": 1,
            "text": "Sample research text.",
        }
    ]

    output_file = tmp_path / "data" / "chunk.json"

    save_chunk_records(records, output_file)

    assert output_file.exists()
    assert output_file.parent.is_dir()

def test_save_chunk_records_handles_empty_list(tmp_path):
    records = []
    output_file = tmp_path / "chunks.json"

    save_chunk_records(records, output_file)

    with open(output_file, "r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert saved_records == []

def test_save_chunk_records_preserves_unicode_text(tmp_path):
    records = [
        {
            "source": "amharic_research.pdf",
            "chunk_index": 1,
            "text": "ሰላም — AI supports scientific research.",
        }
    ]

    output_file = tmp_path / "chunks.json"

    save_chunk_records(records, output_file)

    with open(output_file, "r", encoding="utf-8") as file:
        saved_records = json.load(file)

    assert saved_records == records

    saved_text = output_file.read_text(encoding="utf-8")
    assert "ሰላም" in saved_text

from main import load_chunk_records

def test_load_chunk_records_reads_correct_data(tmp_path):
    records = [
        {
            "source": "research_paper.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful."
    }
    ]

    input_file = tmp_path / "chunks.json"
    with open(input_file, "w", encoding="utf-8") as file:
        json.dump(records, file)

    loaded_records = load_chunk_records(input_file)
    assert loaded_records == records

def test_load_chunk_records_handles_empty_list(tmp_path):
    input_file = tmp_path / "chunks.json"
    input_file.write_text("[]", encoding="utf-8")

    loaded_records = load_chunk_records(input_file)

    assert loaded_records == []

def test_load_chunk_records_missing_file(tmp_path):
    input_file = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_chunk_records(input_file)

def test_load_chunk_records_preserve_unicode(tmp_path):
    records = [
         {"source": "research.pdf",
            "chunk_index": 1,
            "text": "የማሽን ትምህርት"}
    ]  

    input_file = tmp_path / "chunks.json"

    with open(input_file, "w", encoding="utf") as file:
        json.dump(records, file, ensure_ascii=False)

    loaded_records = load_chunk_records(input_file)

    assert loaded_records == records

from main import search_chunks

def test_search_chunks_finds_matching_records():
    records =  [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful in healthcare."
        },
        {
            "source": "paper2.pdf",
            "chunk_index": 2,
            "text": "Neural networks analyze medical images."
        },
        {
            "source": "paper3.pdf",
            "chunk_index": 1,
            "text": "Machine learning can detect diseases."
        }
    ]

    results = search_chunks(records, "machine learning")

    assert len(results) == 2
    assert results[0]["source"] == "paper1.pdf"
    assert results[1]["source"] == "paper3.pdf"

def test_search_chunks_is_case_insensitive():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine Learning improves medical diagnosis."
        }
    ]

    results = search_chunks(records, "MACHINE LEARNING")

    assert len(results) == 1
    assert results[0]["source"] == "paper1.pdf"

def test_search_chunks_returns_empty_list_when_no_match():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning improves medical diagnosis."
        }
    ]

    results = search_chunks(records, "robotics")

    assert results == []

def test_search_chunks_rejects_empty_query():
    records = [{
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning improves medical diagnosis."
        }]

    with pytest.raises(ValueError):
        search_chunks(records, "")

def test_search_chunks_rejects_whitespace_query():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning improves medical diagnosis."
        }
    ]

    with pytest.raises(ValueError):
        search_chunks(records, "   ")

def test_search_chunks_preserves_chunk_metadata():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 4,
            "text": "Machine learning improves medical diagnosis."
        }
    ]

    results = search_chunks(records, "machine learning")

    assert results[0]["source"] == "paper1.pdf"
    assert results[0]["chunk_index"] == 4
    assert results[0]["text"] == records[0]["text"]

from main import rank_chunks

def test_rank_chunks_sorts_by_score():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful."
        },
        {
            "source": "paper2.pdf",
            "chunk_index": 2,
            "text": (
                "Machine learning is important. "
                "Machine learning is powerful."
            )
        }
    ]

    results = rank_chunks(records, "machine learning")

    assert results[0]["record"]["source"] == "paper2.pdf"
    assert results[1]["record"]["source"] == "paper1.pdf"

def test_rank_chunks_calculates_correct_scores():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful."
        },
        {
            "source": "paper2.pdf",
            "chunk_index": 2,
            "text": (
                "Machine learning is important. "
                "Machine learning is powerful."
            )
        }   
    ]

    results = rank_chunks(records, "machine learning")

    assert results[0]["score"] == 2
    assert results[1]["score"] == 1

def test_rank_chunks_is_case_insensitive():
    records = [
         {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine Learning is useful."
        }
    ]

    results = rank_chunks(records, "MACHINE LEARNING")

    assert len(results) == 1
    assert results[0]["score"] == 1

def test_rank_chunks_returns_empty_list_when_no_match():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful."
        }
    ]

    results = rank_chunks(records, "robotics")

    assert results == []

def test_rank_chunks_rejects_empty_query():
    records = []

    with pytest.raises(ValueError):
        rank_chunks(records, "")

def test_rank_chunks_rejects_whitespace_query():
    records = []

    with pytest.raises(ValueError):
        rank_chunks(records, "    ")

def test_rank_chunks_preserves_meta_data():
    records = [
        {
            "source": "research.pdf",
            "chunk_index": 5,
            "text": "Machine learning is useful."
        }
    ]

    results = rank_chunks(records, "machine learning")

    assert results[0]["record"]["source"] == "research.pdf"
    assert results[0]["record"]["chunk_index"] == 5
    assert results[0]["record"]["text"] == records[0]["text"]

def test_rank_chunks_handles_equal_scores():
    records = [
        {
            "source": "paper1.pdf",
            "chunk_index": 1,
            "text": "Machine learning is useful."
        },
        {
            "source": "paper2.pdf",
            "chunk_index": 2,
            "text": "Machine learning is powerful."
        }
    ]

    results = rank_chunks(records, "machine learning")

    assert len(results) == 2
    assert results[0]["score"] == 1
    assert results[1]["score"] == 1

from main import rank_chunks_tfidf

def test_rank_chunks_tfidf_rejects_whitespace_query():
    records = [{"source": "a.pdf", "chunk_index": 0, "text": "neural networks"}]

    with pytest.raises(ValueError):
        rank_chunks_tfidf(records, "    ")

def test_rank_chunks_tfidf_returns_empty_list_for_empty_records():
    records = []

    results = rank_chunks_tfidf(records, "machine learning")
    assert results == []

def test_rank_chunks_tfidf_ranks_more_relevant_chunk_first():
    records = [
        {"source": "b.pdf", "chunk_index": 1, "text": "neural networks are everywhere"},
        {"source": "a.pdf", "chunk_index": 0, "text": "neural neural neural networks"},
    ]

    results = rank_chunks_tfidf(records, "neural")
    assert results[0]["record"] == records[1] 
    assert results[0]["score"] > results[1]["score"]

def test_rank_chunks_tfidf_returns_empty_list_for_absent_term():
    records = [
        {"source": "a.pdf", "chunk_index": 0, "text": "neural networks"},
        {"source": "a.pdf", "chunk_index": 1, "text": "deep learning models"},
    ]

    assert rank_chunks_tfidf(records, "quantum") == []

def test_rank_chunks_tfidf_preserves_record_metadata():
    records = [{"source": "a.pdf", "chunk_index": 0, "text": "neural networks"}]

    results = rank_chunks_tfidf(records, "neural")

    assert results[0]["record"]["source"] == "a.pdf"
    assert results[0]["record"]["chunk_index"] == 0
    assert isinstance(results[0]["score"], float)

import numpy as np

class FakeModel:
    """Tiny stand-in: 'car'/'automobile' -> vehicle axis, 'banana' -> food axis."""
    def encode(self, texts):
        vectors = []
        for text in texts:
            text = text.lower()
            vehicle = 1.0 if ("car" in text or "automobile" in text) else 0.0
            food = 1.0 if "banana" in text else 0.0
            vectors.append([vehicle, food])
        return np.array(vectors)

from main import rank_chunks_semantic

def test_rank_chunks_semantic_ranks_by_meaning(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "I ate a banana"},
        {"source": "a.pdf", "chunk_index": 2, "text": "The automobile was fast"},
    ]

    results = rank_chunks_semantic(records, "car")
    assert results[0]["record"] == records[1]
    assert results[0]["score"] > results[1]["score"]

def test_rank_chunks_semantic_respects_top_k(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "a car"},
        {"source": "a.pdf", "chunk_index": 2, "text": "an automobile"},
        {"source": "a.pdf", "chunk_index": 3, "text": "a banana"},
    ]

    results = rank_chunks_semantic(records, "car", top_k=2)

    assert len(results) == 2

def test_rank_chunks_semantics_rejects_empty_query():
    with pytest.raises(ValueError):
        rank_chunks_semantic([{"source": "a.pdf", "chunk_index": 1, "text": "x"}], "    ")

def test_rank_chunks_semantics_rejects_invalid_top_k():
    with pytest.raises(ValueError):
        rank_chunks_semantic([{"source": "a.pdf", "chunk_index": 1, "text": "x"}], "car", top_k=0)

def test_rank_chunks_semantics_returns_empty_list_for_empty_records():
    assert rank_chunks_semantic([], "car") == []

from main import embed_chunks

def test_embed_chunks_adds_embedding_to_each_record(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "a car"},
        {"source": "a.pdf", "chunk_index": 2, "text": "a banana"},
    ]

    results = embed_chunks(records)

    assert len(results) == 2
    for result in results:
        assert len(result["embedding"]) == 2
        assert isinstance(result["embedding"], list)


def test_embed_chunks_preserves_metadata_and_leaves_originals_unchanged(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [{"source": "a.pdf", "chunk_index": 1, "text": "a car"}]

    results = embed_chunks(records)

    assert results[0]["source"] == "a.pdf"
    assert results[0]["chunk_index"] == 1
    assert results[0]["text"] == "a car"
    assert "embedding" not in records[0]


def test_embed_chunks_returns_empty_list_for_empty_records():
    assert embed_chunks([]) == []

def test_rank_chunks_semantic_respects_min_score_drops_weak_matches(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "I ate a banana"},
        {"source": "a.pdf", "chunk_index": 2, "text": "The automobile was fast"},
    ]

    results = rank_chunks_semantic(records, "car", min_score=0.5)

    assert len(results) == 1
    assert results[0]["record"] == records[1]

def test_rank_chunks_semantic_without_min_score_keeps_all_up_to_top_k(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "I ate a banana"},
        {"source": "a.pdf", "chunk_index": 2, "text": "The automobile was fast"},
    ]

    results = rank_chunks_semantic(records, "car")

    assert len(results) == 2

def test_rank_chunks_semantic_returns_empty_list_when_nothing_meets_min_score(monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    records = [
        {"source": "a.pdf", "chunk_index": 1, "text": "I ate a banana"},
        {"source": "a.pdf", "chunk_index": 2, "text": "Plain text"},
    ]

    assert rank_chunks_semantic(records, "car", min_score=0.5) == []

from main import add_chunks, get_chroma_collection

def make_records():
    return [
        {"source": "a.pdf", "chunk_index": 1, "text": "a car", "embedding": [1.0, 0.0]},
        {"source": "a.pdf", "chunk_index": 2, "text": "a banana", "embedding": [0.0, 1.0]},
    ]

def test_add_chunks_stores_records(tmp_path):
    stored = add_chunks("u1", make_records(), db_path=str(tmp_path))
    assert stored == 2
    assert get_chroma_collection(str(tmp_path)).count() == 2

def test_add_chunks_saves_text_and_metadata(tmp_path):
    add_chunks("u1", make_records(), db_path=str(tmp_path))
    result = get_chroma_collection(str(tmp_path)).get(ids=["u1:a.pdf:2"])

    assert result["documents"][0] == "a banana"
    assert result["metadatas"][0]["user_id"] == "u1"
    assert result["metadatas"][0]["source"] == "a.pdf"
    assert result["metadatas"][0]["chunk_index"] == 2


def test_add_chunks_twice_does_not_create_duplicates(tmp_path):
    add_chunks("u1", make_records(), db_path=str(tmp_path))
    add_chunks("u1", make_records(), db_path=str(tmp_path))

    assert get_chroma_collection(str(tmp_path)).count() == 2


def test_add_chunks_requires_user_id(tmp_path):
    with pytest.raises(ValueError):
        add_chunks("", make_records(), db_path=str(tmp_path))


def test_add_chunks_returns_zero_for_empty_records(tmp_path):
    assert add_chunks("u1", [], db_path=str(tmp_path)) == 0

from main import search_user_chunks

def store_demo_chunks(tmp_path):
    add_chunks(
        "u1",
        [
            {"source": "a.pdf", "chunk_index": 1, "text": "a car", "embedding": [1.0, 0.0]},
            {"source": "a.pdf", "chunk_index": 2, "text": "a banana", "embedding": [0.0, 1.0]},
        ],
        db_path=str(tmp_path),
    )


def test_search_user_chunks_ranks_best_match_first(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_demo_chunks(tmp_path)

    results = search_user_chunks("u1", "car", db_path=str(tmp_path))

    assert results[0]["record"]["text"] == "a car"
    assert results[0]["score"] == pytest.approx(1.0)
    assert results[1]["record"]["text"] == "a banana"
    assert results[1]["score"] == pytest.approx(0.0, abs=1e-6)


def test_search_user_chunks_never_returns_another_users_chunks(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    add_chunks(
        "u1",
        [{"source": "a.pdf", "chunk_index": 1, "text": "u1 car notes", "embedding": [1.0, 0.0]}],
        db_path=str(tmp_path),
    )
    add_chunks(
        "u2",
        [{"source": "b.pdf", "chunk_index": 1, "text": "u2 secret thesis", "embedding": [1.0, 0.0]}],
        db_path=str(tmp_path),
    )

    results = search_user_chunks("u1", "car", top_k=5, db_path=str(tmp_path))

    texts = [result["record"]["text"] for result in results]
    assert texts == ["u1 car notes"]


def test_search_user_chunks_min_score_drops_weak_matches(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_demo_chunks(tmp_path)

    results = search_user_chunks("u1", "car", min_score=0.5, db_path=str(tmp_path))

    assert len(results) == 1
    assert results[0]["record"]["text"] == "a car"


def test_search_user_chunks_respects_top_k(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_demo_chunks(tmp_path)

    results = search_user_chunks("u1", "car", top_k=1, db_path=str(tmp_path))

    assert len(results) == 1


def test_search_user_chunks_returns_empty_list_for_user_with_no_chunks(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_demo_chunks(tmp_path)

    assert search_user_chunks("nobody", "car", db_path=str(tmp_path)) == []


def test_search_user_chunks_rejects_empty_query(tmp_path):
    with pytest.raises(ValueError):
        search_user_chunks("u1", "   ", db_path=str(tmp_path))


def test_search_user_chunks_requires_user_id(tmp_path):
    with pytest.raises(ValueError):
        search_user_chunks("", "car", db_path=str(tmp_path))

from main import delete_user_documents

def store_two_users(tmp_path):
    for user_id in ["u1", "u2"]:
        add_chunks(
            user_id,
            [
                {"source": "a.pdf", "chunk_index": 1, "text": "a", "embedding": [1.0, 0.0]},
                {"source": "b.pdf", "chunk_index": 1, "text": "b", "embedding": [0.0, 1.0]},
            ],
            db_path=str(tmp_path),
        )


def test_delete_user_documents_removes_only_that_users_paper(tmp_path):
    store_two_users(tmp_path)

    deleted = delete_user_documents("u1", "a.pdf", db_path=str(tmp_path))

    remaining = sorted(get_chroma_collection(str(tmp_path)).get()["ids"])
    assert deleted == 1
    assert remaining == ["u1:b.pdf:1", "u2:a.pdf:1", "u2:b.pdf:1"]

def test_delete_user_documents_returns_zero_if_no_existing_paper(tmp_path):
    store_two_users(tmp_path)

    deleted = delete_user_documents("u1", "nonexistent.pdf", db_path=str(tmp_path))

    remaining = sorted(get_chroma_collection(str(tmp_path)).get()["ids"])

    assert deleted == 0
    assert remaining == ["u1:a.pdf:1", "u1:b.pdf:1", "u2:a.pdf:1", "u2:b.pdf:1"]

def test_delete_user_documents_when_an_empty_userid(tmp_path):
    store_two_users(tmp_path)

    with pytest.raises(ValueError):
        delete_user_documents("", "a.pdf", db_path=str(tmp_path))

def test_delete_user_documents_when_an_empty_source(tmp_path):
    store_two_users(tmp_path)

    with pytest.raises(ValueError):
        delete_user_documents("u1", "", db_path=str(tmp_path))

from main import build_rag_prompt, SOURCE_TAGS

def make_results():
    return [
        {"record": {"source": "a.pdf", "chunk_index": 3, "text": "RSA is vulnerable."}, "score": 0.5},
        {"record": {"source": "b.pdf", "chunk_index": 7, "text": "Lattices resist attacks."}, "score": 0.4},
    ]


def test_build_rag_prompt_labels_each_source():
    prompt = build_rag_prompt("Which systems are weak?", make_results())

    assert "[1] (a.pdf, chunk 3)" in prompt
    assert "RSA is vulnerable." in prompt
    assert "[2] (b.pdf, chunk 7)" in prompt
    assert "Lattices resist attacks." in prompt


def test_build_rag_prompt_works_without_any_results():
    prompt = build_rag_prompt("What is a lattice?", [])

    assert "What is a lattice?" in prompt
    assert "no passages were found" in prompt


def test_build_rag_prompt_contains_the_question():
    assert "Which systems are weak?" in build_rag_prompt("Which systems are weak?", make_results())


def test_build_rag_prompt_lists_all_source_tags():
    prompt = build_rag_prompt("Any question", make_results())

    for tag in SOURCE_TAGS:
        assert f"SOURCE: {tag}" in prompt


def test_build_rag_prompt_rejects_empty_question():
    with pytest.raises(ValueError):
        build_rag_prompt("   ", make_results())

from main import split_source_tag, get_warning

def test_split_source_tag_reads_papers_tag():
    tag, text = split_source_tag("SOURCE: PAPERS\nRSA is weak [1].")

    assert tag == "PAPERS"
    assert text == "RSA is weak [1]."


def test_split_source_tag_is_case_insensitive():
    assert split_source_tag("source: partial\nSome text") == ("PARTIAL", "Some text")


def test_split_source_tag_defaults_to_general_when_tag_is_missing():
    assert split_source_tag("Just an answer.") == ("GENERAL", "Just an answer.")


def test_split_source_tag_handles_markdown_around_the_tag():
    assert split_source_tag("**SOURCE: PAPERS**\nText") == ("PAPERS", "Text")


def test_split_source_tag_treats_unknown_tag_as_general():
    tag, text = split_source_tag("SOURCE: MAYBE\nText")

    assert tag == "GENERAL"
    assert "Text" in text


def test_get_warning_only_for_non_paper_answers():
    assert get_warning("PAPERS") is None
    assert get_warning("PARTIAL") 
    assert get_warning("GENERAL")

def test_source_tags_have_the_exact_expected_values():
    assert SOURCE_TAGS == ("PAPERS", "PARTIAL", "GENERAL")

from main import answer_question, make_openrouter_llm
import requests

def store_rsa_chunk(tmp_path):
    add_chunks(
        "u1",
        [{"source": "a.pdf", "chunk_index": 3, "text": "RSA is vulnerable.", "embedding": [1.0, 0.0]}],
        db_path=str(tmp_path),
    )


def test_answer_question_from_papers(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)

    result = answer_question(
        "u1", "car", lambda prompt: "SOURCE: PAPERS\nRSA is weak [1].", db_path=str(tmp_path)
    )

    assert result["source"] == "PAPERS"
    assert result["answer"] == "RSA is weak [1]."
    assert result["warning"] is None
    assert result["sources"][0]["record"]["source"] == "a.pdf"


def test_answer_question_general_warns_and_returns_no_sources(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)

    result = answer_question(
        "u1", "car", lambda prompt: "SOURCE: GENERAL\nA lattice is a grid.", db_path=str(tmp_path)
    )

    assert result["source"] == "GENERAL"
    assert result["warning"]
    assert result["sources"] == []


def test_answer_question_sends_retrieved_text_to_the_llm(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)
    seen = []

    def spy_llm(prompt):
        seen.append(prompt)
        return "SOURCE: PAPERS\nOK"

    answer_question("u1", "car", spy_llm, db_path=str(tmp_path))

    assert "RSA is vulnerable." in seen[0]


def test_answer_question_missing_tag_is_treated_as_general(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)

    result = answer_question("u1", "car", lambda prompt: "No tag here.", db_path=str(tmp_path))

    assert result["source"] == "GENERAL"
    assert result["warning"]


class FakeResponse:
    def __init__(self, data, fail=False):
        self._data = data
        self._fail = fail

    def raise_for_status(self):
        if self._fail:
            raise requests.HTTPError("429 Too Many Requests")

    def json(self):
        return self._data


def test_openrouter_llm_sends_prompt_and_returns_reply(monkeypatch):
    captured = {}

    def fake_post(url, headers, json, timeout):
        captured["headers"] = headers
        captured["json"] = json
        return FakeResponse({"choices": [{"message": {"content": "SOURCE: PAPERS\nHi"}}]})

    monkeypatch.setattr("main.requests.post", fake_post)

    llm = make_openrouter_llm("key123", "some/model:free")

    assert llm("Hello") == "SOURCE: PAPERS\nHi"
    assert captured["headers"]["Authorization"] == "Bearer key123"
    assert captured["json"]["model"] == "some/model:free"
    assert captured["json"]["messages"][0]["content"] == "Hello"


def test_openrouter_llm_raises_on_http_error(monkeypatch):
    monkeypatch.setattr("main.requests.post", lambda *a, **k: FakeResponse({}, fail=True))

    with pytest.raises(requests.HTTPError):
        make_openrouter_llm("key123", "some/model:free")("Hello")


def test_make_openrouter_llm_requires_key_and_model():
    with pytest.raises(ValueError):
        make_openrouter_llm("", "some/model:free")
    with pytest.raises(ValueError):
        make_openrouter_llm("key123", "")

import pymupdf
from main import ingest_pdf

class ConstantModel:
    """Gives every text the same non-zero vector."""
    def encode(self, texts):
        return np.array([[1.0, 0.0] for _ in texts])


def make_pdf(path, text=None):
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    doc.save(str(path))
    doc.close()


def test_ingest_pdf_stores_chunks(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: ConstantModel())
    pdf = tmp_path / "paper.pdf"
    make_pdf(pdf, "\n".join(["RSA is vulnerable."] * 6))
    db = str(tmp_path / "db")

    stored = ingest_pdf("u1", pdf, db_path=db, chunk_size=20, overlap=5)

    collection = get_chroma_collection(db)
    assert stored > 1
    assert collection.count() == stored
    assert collection.get()["metadatas"][0]["source"] == "paper.pdf"


def test_ingest_pdf_twice_does_not_duplicate(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: ConstantModel())
    pdf = tmp_path / "paper.pdf"
    make_pdf(pdf, "\n".join(["RSA is vulnerable."] * 6))
    db = str(tmp_path / "db")

    first = ingest_pdf("u1", pdf, db_path=db, chunk_size=20, overlap=5)
    second = ingest_pdf("u1", pdf, db_path=db, chunk_size=20, overlap=5)

    assert first == second
    assert get_chroma_collection(db).count() == first


def test_ingest_pdf_removes_stale_chunks_when_paper_gets_shorter(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: ConstantModel())
    pdf = tmp_path / "paper.pdf"
    db = str(tmp_path / "db")

    make_pdf(pdf, "\n".join(["RSA is vulnerable."] * 6))
    ingest_pdf("u1", pdf, db_path=db, chunk_size=20, overlap=5)

    make_pdf(pdf, "RSA is weak.")
    stored = ingest_pdf("u1", pdf, db_path=db, chunk_size=20, overlap=5)

    assert stored == 1
    assert get_chroma_collection(db).count() == 1


def test_ingest_pdf_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        ingest_pdf("u1", tmp_path / "nothing.pdf", db_path=str(tmp_path / "db"))


def test_ingest_pdf_rejects_pdf_without_text(tmp_path):
    pdf = tmp_path / "blank.pdf"
    make_pdf(pdf)

    with pytest.raises(ValueError):
        ingest_pdf("u1", pdf, db_path=str(tmp_path / "db"))


def test_ingest_pdf_requires_user_id(tmp_path):
    with pytest.raises(ValueError):
        ingest_pdf("", tmp_path / "paper.pdf", db_path=str(tmp_path / "db"))

from main import make_safe_llm, LLMUnavailableError

class FakeStatus:
    def __init__(self, status_code):
        self.status_code = status_code


def http_error(status_code):
    return requests.HTTPError("failed", response=FakeStatus(status_code))


def llm_that_raises(error):
    def llm(prompt):
        raise error
    return llm


def test_safe_llm_passes_good_replies_through():
    safe = make_safe_llm(lambda prompt: "SOURCE: PAPERS\nHi")

    assert safe("question") == "SOURCE: PAPERS\nHi"


def test_safe_llm_turns_rate_limit_into_friendly_error():
    safe = make_safe_llm(llm_that_raises(http_error(429)))

    with pytest.raises(LLMUnavailableError):
        safe("question")


def test_safe_llm_turns_server_error_into_friendly_error():
    safe = make_safe_llm(llm_that_raises(http_error(503)))

    with pytest.raises(LLMUnavailableError):
        safe("question")


def test_safe_llm_does_not_hide_wrong_key_errors():
    safe = make_safe_llm(llm_that_raises(http_error(401)))

    with pytest.raises(requests.HTTPError):
        safe("question")


def test_safe_llm_turns_timeouts_into_friendly_error():
    safe = make_safe_llm(llm_that_raises(requests.Timeout("slow")))

    with pytest.raises(LLMUnavailableError):
        safe("question")


def test_safe_llm_rejects_empty_replies():
    safe = make_safe_llm(lambda prompt: "   ")

    with pytest.raises(LLMUnavailableError):
        safe("question")

from main import consume_quota, QuotaExceededError

def test_consume_quota_counts_down(tmp_path):
    db = str(tmp_path / "usage.db")

    assert consume_quota("u1", 3, db_path=db, today="2026-12-20") == 2
    assert consume_quota("u1", 3, db_path=db, today="2026-12-20") == 1
    assert consume_quota("u1", 3, db_path=db, today="2026-12-20") == 0


def test_consume_quota_blocks_after_the_limit(tmp_path):
    db = str(tmp_path / "usage.db")
    consume_quota("u1", 2, db_path=db, today="2026-12-20")
    consume_quota("u1", 2, db_path=db, today="2026-12-20")

    with pytest.raises(QuotaExceededError):
        consume_quota("u1", 2, db_path=db, today="2026-12-20")


def test_consume_quota_is_per_user(tmp_path):
    db = str(tmp_path / "usage.db")
    consume_quota("u1", 1, db_path=db, today="2026-12-20")

    assert consume_quota("u2", 1, db_path=db, today="2026-12-20") == 0


def test_consume_quota_resets_on_a_new_day(tmp_path):
    db = str(tmp_path / "usage.db")
    consume_quota("u1", 1, db_path=db, today="2026-12-20")

    assert consume_quota("u1", 1, db_path=db, today="2026-12-21") == 0


def test_consume_quota_validates_input(tmp_path):
    db = str(tmp_path / "usage.db")

    with pytest.raises(ValueError):
        consume_quota("", 3, db_path=db)
    with pytest.raises(ValueError):
        consume_quota("u1", 0, db_path=db)

from main import refund_quota, ask_question

def test_refund_quota_gives_one_question_back(tmp_path):
    db = str(tmp_path / "usage.db")
    consume_quota("u1", 2, db_path=db, today="2026-12-20")
    consume_quota("u1", 2, db_path=db, today="2026-12-20")

    refund_quota("u1", db_path=db, today="2026-12-20")

    assert consume_quota("u1", 2, db_path=db, today="2026-12-20") == 0


def test_refund_quota_never_goes_below_zero(tmp_path):
    db = str(tmp_path / "usage.db")
    consume_quota("u1", 2, db_path=db, today="2026-12-20")

    refund_quota("u1", db_path=db, today="2026-12-20")
    refund_quota("u1", db_path=db, today="2026-12-20")

    assert consume_quota("u1", 2, db_path=db, today="2026-12-20") == 1


def test_ask_question_returns_answer_and_remaining_count(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)

    result = ask_question(
        "u1", "car", lambda prompt: "SOURCE: PAPERS\nRSA is weak [1].",
        daily_limit=3, db_path=str(tmp_path), usage_db=str(tmp_path / "usage.db"),
    )

    assert result["source"] == "PAPERS"
    assert result["remaining_questions"] == 2


def test_ask_question_blocks_without_calling_the_llm_when_quota_is_used_up(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)
    usage = str(tmp_path / "usage.db")
    calls = []

    def spy_llm(prompt):
        calls.append(prompt)
        return "SOURCE: PAPERS\nOK"

    ask_question("u1", "car", spy_llm, daily_limit=1, db_path=str(tmp_path), usage_db=usage)

    with pytest.raises(QuotaExceededError):
        ask_question("u1", "car", spy_llm, daily_limit=1, db_path=str(tmp_path), usage_db=usage)

    assert len(calls) == 1


def test_ask_question_refunds_the_quota_when_the_llm_is_busy(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)
    usage = str(tmp_path / "usage.db")

    with pytest.raises(LLMUnavailableError):
        ask_question(
            "u1", "car", llm_that_raises(http_error(429)),
            daily_limit=1, db_path=str(tmp_path), usage_db=usage,
        )

    result = ask_question(
        "u1", "car", lambda prompt: "SOURCE: PAPERS\nOK",
        daily_limit=1, db_path=str(tmp_path), usage_db=usage,
    )
    assert result["remaining_questions"] == 0


def test_ask_question_does_not_charge_for_an_empty_question(tmp_path, monkeypatch):
    monkeypatch.setattr("main.get_embedding_model", lambda: FakeModel())
    store_rsa_chunk(tmp_path)
    usage = str(tmp_path / "usage.db")

    with pytest.raises(ValueError):
        ask_question("u1", "   ", lambda prompt: "x", daily_limit=1, db_path=str(tmp_path), usage_db=usage)

    result = ask_question(
        "u1", "car", lambda prompt: "SOURCE: PAPERS\nOK",
        daily_limit=1, db_path=str(tmp_path), usage_db=usage,
    )
    assert result["remaining_questions"] == 0

from main import list_user_documents

def test_list_user_documents_returns_sorted_unique_names(tmp_path):
    store_two_users(tmp_path)

    assert list_user_documents("u1", db_path=str(tmp_path)) == ["a.pdf", "b.pdf"]


def test_list_user_documents_only_shows_that_users_papers(tmp_path):
    store_two_users(tmp_path)
    delete_user_documents("u1", "a.pdf", db_path=str(tmp_path))

    assert list_user_documents("u1", db_path=str(tmp_path)) == ["b.pdf"]
    assert list_user_documents("u2", db_path=str(tmp_path)) == ["a.pdf", "b.pdf"]


def test_list_user_documents_is_empty_for_a_user_with_no_papers(tmp_path):
    store_two_users(tmp_path)

    assert list_user_documents("nobody", db_path=str(tmp_path)) == []


def test_list_user_documents_requires_user_id(tmp_path):
    with pytest.raises(ValueError):
        list_user_documents("", db_path=str(tmp_path))
        

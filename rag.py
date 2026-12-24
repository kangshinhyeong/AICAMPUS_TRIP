import json
import threading

from search_flow import build_search_graph
from pathlib import Path

from langchain_core.tools import tool
from langchain_chroma import Chroma
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.retrievers import BM25Retriever
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DOCUMENTS = Path(__file__).resolve().parent / "documents"
EMBEDDING_MODEL = "text-embedding-3-small"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"


def load_chunks(directory=DOCUMENTS):
    """PDF 페이지를 청크로 나누고 출처·페이지·청크 ID를 붙인다."""
    # TODO(Q1): PDF를 페이지별로 읽고 청크를 나눈 뒤 source, page, chunk_id를 채운다.

    chunks = []

    splitter = RecursiveCharacterTextSplitter(
        # 이전 실습 코드에서 가져온 값
        chunk_size=500,
        chunk_overlap=50
    )

    for each_pdf_path in directory.iterdir():
        # mode = page(지금 보니까 Default 값이 page임)로 하여 TODO에 명시된 '페이지별로 읽고'라는 조건 충족
        loader = PyPDFLoader(
            file_path=each_pdf_path,
            mode="page"
        )

        # PDF를 페이지별로 읽어 page_content와 metadata를 가진 Document 객체 생성
        pages = loader.load()

        # 각 페이지를 청크로 나누어 Document 객체의 리스트로 저장
        docs = splitter.split_documents(pages)

        # enumerate(docs)는 docs를 순회하면서 인덱스와 실제 요소를 함께 반환하는 역할: i에는 청크의 인덱스(0부터 시작), doc에는 개별 청크가 저장됨
        for i, doc in enumerate(docs, start= 1):
            doc.metadata["source"] = each_pdf_path.name               # source에 PDF 파일명 저장 (예: "busan_guide.pdf")
            doc.metadata["page"] += 1                                 # 기존 페이지 번호가 0부터 시작하므로 1을 더함 (예: 0 → 1)
            doc.metadata["chunk_id"] = f"{each_pdf_path.name}_{i}"    # 파일명과 청크 인덱스를 조합하여 고유 ID 저장 (예: "busan_guide.pdf_1")

            # 메타데이터가 추가된 개별 청크를 전체 청크 리스트에 추가
            chunks.append(doc)

    # build_index 에서 chunks 변수에 저장하니까 가독성을 위해 이름 맞추기
    return chunks

    raise NotImplementedError('Q1 구현 필요')


def build_index(directory=DOCUMENTS, embeddings=None):
    chunks = load_chunks(directory)
    ids = [doc.metadata["chunk_id"] for doc in chunks]
    vector = Chroma.from_documents(
        chunks, embedding=embeddings if embeddings is not None else OpenAIEmbeddings(model=EMBEDDING_MODEL),
        ids=ids, collection_name="course_v2",
    )
    keyword = BM25Retriever.from_documents(chunks, k=min(6, len(chunks)))
    return vector.as_retriever(search_kwargs={"k": min(6, len(chunks))}), keyword


def hybrid_search(query, vector, keyword):
    """두 순위를 역순위 점수로 합치고 청크 ID 기준 중복을 제거한다."""
    # TODO(Q2): 두 검색기의 결과를 청크 ID로 합치고 순위 점수가 높은 후보를 정렬한다.
    # 위의 build_index 함수 정의 부분을 보면, 지금 hybrid_search 함수의 인자로 들어가는 vector와 keyword로 들어가는 것은 벡터 검색기, 키워드 검색기(BM25) 객체임
    # 두 순위를 합하고 중복을 제거하는 건 우리가 배운 RRF와 같은 개념, 코드 차용

    result_list = [vector.invoke(query), keyword.invoke(query)]
    c = 60

    # ① 점수 및 Chunk 저장용 딕셔너리 초기화
    scores, items = {}, {}

    # ② 각 검색 결과 목록 순회 (BM25, 벡터 검색 등)
    for results in result_list:

        # 검색 결과에 1위부터 순위 부여
        for rank, item in enumerate(results, start=1):

            # ③ Chunk별 RRF 점수 계산 및 누적
            # 기존 점수가 없으면 0으로 초기화
            # Document 객체의 메타데이터에서 청크 ID 추출
            chunk_id = item.metadata["chunk_id"]

            # 기존 점수가 없으면 0으로 초기화하고 RRF 점수 누적
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (c + rank)

            # 동일한 chunk_id는 덮어쓰므로 중복 제거
            items[chunk_id] = item



    # ④ 누적 점수를 기준으로 내림차순 정렬 후 ID 추출
    best = sorted(scores, key=scores.get, reverse=True)

    result = []

    for cid in best:
        result.append(items[cid])

    # 누적 점수가 높은 순서대로 Document 객체 리스트 반환
    return result


    raise NotImplementedError('Q2 구현 필요')


def rerank(query, candidates, ranker, limit=3):
    """Cross-Encoder 점수로 재정렬하고 근거와 출처를 반환한다."""
    # TODO(Q3): 질문·청크 쌍을 점수화하고 text, source, page가 담긴 상위 근거를 반환한다.
    # ① 검색 후보가 없으면 종료
    if not candidates:
        return []

    # ② 질문과 후보 Chunk 간 관련도 점수 계산
    scores = ranker.score([(query, c.page_content) for c in candidates])

    # ③ 관련도 점수 기준 내림차순 정렬
    order = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)

    # 상위 근거(AISHIFT 내 limit=3이 상위 기준이라고 명시됨)의 text, source, page 반환
    result = []

    for i in order[:limit]:
        doc = candidates[i]

        result.append({
            "text": doc.page_content,
            "source": doc.metadata["source"],
            "page": doc.metadata["page"]
        })

    return result


    raise NotImplementedError('Q3 구현 필요')

def build_search_tool(review, directory=DOCUMENTS):
    @tool
    def search_documents(query: str) -> str:
        """프로젝트 PDF에서 정책, 규정, 공략 등의 근거와 페이지를 검색한다."""
        nonlocal index, ranker
        with lock:  # 병렬 첫 검색이 인덱스를 동시에 만들지 않도록 한다.
            if index is None:
                index = build_index(directory)
            if ranker is None:
                ranker = HuggingFaceCrossEncoder(
                    model_name=RERANK_MODEL, model_kwargs={"device": "cpu"}
                )
        vector, keyword = index

        def retrieve(question):
            return rerank(question, hybrid_search(question, vector, keyword), ranker)

        # TODO(Q4): build_search_graph(retrieve, review)를 만들고 invoke 결과의 result를 JSON으로 반환한다.
        # 입력 상태는 original=query, query=query, rewrites=0이다.
        search_graph = build_search_graph(retrieve, review)
        result = search_graph.invoke({"original": query, "query": query, "rewrites": 0})["result"]
        return json.dumps(result, ensure_ascii=False)

        raise NotImplementedError("Q4 구현 필요")

    index = ranker = None
    lock = threading.Lock()
    return search_documents

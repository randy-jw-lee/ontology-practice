"""2층 저장과 질의: SPARQL 로 적힌 트리플만 조회한다."""

from pathlib import Path

from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent

SUBCLASSES = """
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX pizza: <http://www.co-ode.org/ontologies/pizza/pizza.owl#>
SELECT ?name WHERE {
    ?p rdfs:subClassOf pizza:%s .
    BIND(STRAFTER(STR(?p), "#") AS ?name)
} ORDER BY ?name
"""


def subclass_names(graph: Graph, parent: str) -> list[str]:
    """파일에 직접 적힌 하위 클래스 이름을 돌려준다."""
    return [str(row[0]) for row in graph.query(SUBCLASSES % parent)]  # type: ignore[index]


def main() -> None:
    graph = Graph().parse(ROOT / "pizza.owl")
    for parent in ("NamedPizza", "VegetarianPizza"):
        names = subclass_names(graph, parent)
        print(f"{parent} 의 하위 클래스 {len(names)}개: {names}")
    print(
        "\nVegetarianPizza 가 0개인 이유: SPARQL 은 적힌 트리플만 보고 "
        "추론 결과는 보지 않습니다. 3_reasoner 에서 차이를 확인합니다."
    )


if __name__ == "__main__":
    main()

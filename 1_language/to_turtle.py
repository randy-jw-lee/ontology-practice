"""1층 표준 언어: pizza.owl 을 Turtle 로 바꿔 트리플을 읽는다."""

from pathlib import Path

from rdflib import Graph, URIRef

ROOT = Path(__file__).resolve().parent.parent
PIZZA = "http://www.co-ode.org/ontologies/pizza/pizza.owl#"


def main() -> None:
    graph = Graph().parse(ROOT / "pizza.owl")
    out = Path(__file__).resolve().parent / "pizza.ttl"
    graph.serialize(out, format="turtle")
    print(f"트리플 {len(graph)}개를 {out} 에 저장했습니다.\n")

    # cbd 는 한 주어에 딸린 트리플을 빈 노드까지 따라가 모은다.
    # Protégé 의 Description 한 칸이 트리플 몇 줄인지 보려고 쓴다.
    margherita = graph.cbd(URIRef(PIZZA + "Margherita"))
    margherita.bind("pizza", PIZZA)
    print("Margherita 정의에 해당하는 트리플")
    print(margherita.serialize(format="turtle"))


if __name__ == "__main__":
    main()

"""3층 추론기: Protégé 없이 HermiT 을 돌려 분류와 모순을 확인한다."""

from pathlib import Path

import owlready2
from owlready2 import default_world, get_ontology, sync_reasoner

ROOT = Path(__file__).resolve().parent.parent
PIZZA = "http://www.co-ode.org/ontologies/pizza/pizza.owl#"
# 이 맥에는 Java 가 따로 없어서 Protégé 에 들어 있는 것을 빌려 쓴다.
JAVA = "/Applications/Protégé.app/Contents/jre/bin/java"


def vegetarian_names(pz: owlready2.Namespace) -> list[str]:
    """VegetarianPizza 아래에 있는 이름 있는 피자를 돌려준다."""
    named = set(pz.NamedPizza.subclasses())
    return sorted(c.name for c in pz.VegetarianPizza.descendants() & named)


def main() -> None:
    owlready2.JAVA_EXE = JAVA
    onto = get_ontology(str(ROOT / "pizza.owl")).load()
    pz = onto.get_namespace(PIZZA)

    print(f"추론 전 채식 피자: {vegetarian_names(pz)}")
    with onto:
        sync_reasoner(debug=0)
    print(f"추론 후 채식 피자: {vegetarian_names(pz)}")

    broken = sorted(
        c.name
        for c in default_world.inconsistent_classes()
        if c is not owlready2.Nothing
    )
    print(f"모순 클래스: {broken}")


if __name__ == "__main__":
    main()

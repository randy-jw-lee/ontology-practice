"""4층 활용: 토핑 이름으로 피자를 찾는 작은 프로그램.

사용법: uv run python 4_app/find_pizza.py CheeseTopping
"""

import sys
from pathlib import Path

import owlready2
from owlready2 import get_ontology, sync_reasoner

ROOT = Path(__file__).resolve().parent.parent
PIZZA = "http://www.co-ode.org/ontologies/pizza/pizza.owl#"
JAVA = "/Applications/Protégé.app/Contents/jre/bin/java"


def toppings_of(pizza: owlready2.ThingClass) -> list[owlready2.ThingClass]:
    """피자 정의의 `hasTopping some X` 에서 X 를 모은다."""
    return [
        r.value
        for r in pizza.is_a
        if isinstance(r, owlready2.Restriction)
        and r.type == owlready2.SOME
        and r.property.name == "hasTopping"
    ]


def pizzas_with(
    pz: owlready2.Namespace, topping: owlready2.ThingClass
) -> list[owlready2.ThingClass]:
    """토핑 또는 그 하위 토핑이 들어간 이름 있는 피자를 돌려준다."""
    return sorted(
        (
            p
            for p in pz.NamedPizza.subclasses()
            if any(issubclass(t, topping) for t in toppings_of(p))
        ),
        key=lambda p: str(p.name),
    )


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(
            "사용법: uv run python 4_app/find_pizza.py <토핑 클래스 이름>"
        )
    owlready2.JAVA_EXE = JAVA
    onto = get_ontology(str(ROOT / "pizza.owl")).load()
    pz = onto.get_namespace(PIZZA)
    with onto:
        sync_reasoner(debug=0)

    topping = pz[sys.argv[1]]
    if topping is None or not issubclass(topping, pz.PizzaTopping):
        names = sorted(c.name for c in pz.PizzaTopping.descendants())
        sys.exit(f"모르는 토핑: {sys.argv[1]}\n가능한 값: {names}")

    vegetarian = pz.VegetarianPizza.descendants()
    for pizza in pizzas_with(pz, topping):
        mark = "채식" if pizza in vegetarian else "    "
        tops = ", ".join(t.name for t in toppings_of(pizza))
        print(f"{mark}  {pizza.name}: {tops}")


if __name__ == "__main__":
    main()

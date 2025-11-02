#!/usr/bin/env python3
import json
import argparse
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import os

try:  # NEW
    from IPython.display import Image, display
    _HAS_IPYTHON = True
except Exception:  # NEW
    _HAS_IPYTHON = False


@dataclass
class Nutrition:
    calories: int
    sugar: int
    sodium: int
    fiber: int
    veggies: int

    def health_score(self) -> float:
        score = 100.0
        if self.calories > 600:
            score -= 15
        elif self.calories > 400:
            score -= 5
        score -= min(self.sugar * 1.2, 15)
        if self.sodium > 700:
            score -= 10
        score += min(self.fiber * 2, 10)
        score += min(self.veggies * 3, 15)
        return max(0, min(100, score))


@dataclass
class Recipe:
    name: str
    ingredients: List[str]
    tags: List[str]
    nutrition: Nutrition
    image_path: Optional[str] = None  # NEW

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Recipe":
        return Recipe(
            name=d["name"],
            ingredients=[x.strip().lower() for x in d["ingredients"]],
            tags=[x.strip().lower() for x in d.get("tags", [])],
            nutrition=Nutrition(**d["nutrition"]),
            image_path=d.get("image_path")  # NEW
        )


def load_recipes(path: str) -> List[Recipe]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Recipe.from_dict(r) for r in data["recipes"]]


def parse_fridge_str(s: str) -> List[str]:
    if not s:
        return []
    return [x.strip().lower() for x in s.split(",") if x.strip()]


def recipe_matches_diet(recipe: Recipe, diet: Optional[str]) -> bool:
    if not diet:
        return True
    return diet.lower().strip() in recipe.tags


def score_recipe(
    recipe: Recipe,
    fridge_items: List[str],
    diet: Optional[str],
    max_missing: int,
    alpha_match: float = 0.7,
    alpha_health: float = 0.3
) -> Optional[Dict[str, Any]]:
    if not recipe_matches_diet(recipe, diet):
        return None

    have = [ing for ing in recipe.ingredients if ing in fridge_items]
    missing = [ing for ing in recipe.ingredients if ing not in fridge_items]

    if len(missing) > max_missing:
        return None

    coverage = len(have) / len(recipe.ingredients)
    health = recipe.nutrition.health_score() / 100.0

    score = alpha_match * coverage + alpha_health * health - 0.05 * len(missing)

    return {
        "name": recipe.name,
        "score": score,
        "coverage": coverage,
        "health": recipe.nutrition.health_score(),
        "have": have,
        "missing": missing,
        "tags": recipe.tags,
        "image_path": recipe.image_path  # NEW
    }


def recommend(
    recipes: List[Recipe],
    fridge_items: List[str],
    diet: Optional[str],
    max_missing: int,
    top_n: int
) -> List[Dict[str, Any]]:
    scored = []
    for r in recipes:
        item = score_recipe(r, fridge_items, diet, max_missing)
        if item is not None:
            scored.append(item)
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_n]


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Smart Recipe Generator - local recipe recommender"
    )
    parser.add_argument("--recipes", default="recipes.json",
                        help="Path to local recipes JSON file")
    parser.add_argument("--fridge", default="",
                        help="Comma separated ingredients in your fridge")
    parser.add_argument("--top", type=int, default=5,
                        help="How many recipes to show")
    parser.add_argument("--max-missing", type=int, default=2,
                        help="Max missing ingredients allowed")
    parser.add_argument("--diet", default="",
                        help="Filter by diet tag, e.g. vegetarian / vegan / gluten_free")
    parser.add_argument("--show-images", action="store_true",  # NEW
                        help="Show recipe images if available")
    return parser


def show_image_if_possible(image_path: str):  # NEW
    """Try to show image in notebook; otherwise just print path."""
    if not image_path:
        return
    if not os.path.exists(image_path):
        print(f"  (image not found: {image_path})")
        return
    # If in colab/jupyter
    if _HAS_IPYTHON:
        display(Image(filename=image_path))
    else:
        print(f"  (image: {image_path})")


def interactive_mode(recipes: List[Recipe], show_images: bool):  # MOD
    print("=== Smart Recipe Generator (Interactive Mode) ===")
    fridge_str = input("Enter your ingredients (comma separated): ")
    diet = input("Diet tag? (enter to skip): ")
    try:
        max_missing = int(input("Max missing ingredients allowed (default 2): ") or "2")
    except ValueError:
        max_missing = 2
    try:
        top_n = int(input("How many recipes to show (default 5): ") or "5")
    except ValueError:
        top_n = 5

    fridge_items = parse_fridge_str(fridge_str)
    results = recommend(recipes, fridge_items, diet, max_missing, top_n)

    if not results:
        print("No recipes found. Try relaxing the filters.")
        return

    print(f"\nFound {len(results)} recipes:\n")
    for idx, r in enumerate(results, 1):
        print(f"[{idx}] {r['name']}")
        print(f"  Score: {r['score']:.3f} | Coverage: {r['coverage']*100:.0f}% | Health: {r['health']}")
        print(f"  Matched: {', '.join(r['have']) if r['have'] else '(none)'}")
        print(f"  Missing: {', '.join(r['missing']) if r['missing'] else '0'}")
        print(f"  Tags: {', '.join(r['tags']) if r['tags'] else '(none)'}")
        if show_images and r.get("image_path"):  # NEW
            show_image_if_possible(r["image_path"])
        print()
    print("=== End ===")


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    recipes = load_recipes(args.recipes)

    # no fridge -> interactive
    if not args.fridge:
        interactive_mode(recipes, args.show_images)
        return

    fridge_items = parse_fridge_str(args.fridge)
    results = recommend(
        recipes,
        fridge_items,
        args.diet,
        args.max_missing,
        args.top
    )

    if not results:
        print("No suitable recipes found.")
        return

    print(f"Found {len(results)} recommended recipe(s):\n")
    for idx, r in enumerate(results, 1):
        print(f"[{idx}] {r['name']}")
        print(f"  Score: {r['score']:.3f} | Coverage: {r['coverage']*100:.0f}% | Health: {r['health']}")
        print(f"  Matched ingredients: {', '.join(r['have']) if r['have'] else '(none)'}")
        print(f"  Missing ingredients: {', '.join(r['missing']) if r['missing'] else '0'}")
        if args.show_images and r.get("image_path"):  # NEW
            show_image_if_possible(r["image_path"])
        print()


if __name__ == "__main__":
    main()

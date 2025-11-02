# Smart Recipe Generator

A lightweight, local, Python-based recipe recommender for the COMP9001 Python Project Challenge.

The program asks: **“What ingredients do you have?”**  
Then it recommends recipes from a local JSON database, scores them by ingredient coverage and health index, and shows the top results. It can be run in plain command line (for markers) or in a Jupyter/Colab notebook with a small interactive dashboard (for demo/Padlet).

---

## 1. Project Structure

```text
smart_recipe_project/
├── src/
│   └── smart_recipe.py         # main program (core submission)
├── data/
│   └── recipes.json            # local recipe database
├── images/                     # optional: images shown in notebook
│   ├── tomato_egg.png
│   └── garlic_spinach.png
├── notebooks/                  # optional: demo notebook
│   └── smart_recipe_demo.ipynb
├── docs/                       # optional: description / screenshots
│   └── padlet_description.txt
└── README.md
src/smart_recipe.py → this is the file the tutor should run.

data/recipes.json → all recipes, tags, and nutrition info.

images/ → only needed if you want to display dish pictures.

notebooks/smart_recipe_demo.ipynb → interactive version (ipywidgets + matplotlib).

docs/padlet_description.txt → 100-word Padlet text for the course.

2. How to Run (Command Line)
From the project root:

python src/smart_recipe.py --recipes data/recipes.json \
  --fridge "egg,tomato,spinach,salt,oil" \
  --top 5 \
  --max-missing 2 \
  --diet "vegetarian"
Arguments:

--recipes : path to the JSON file (default: data/recipes.json)

--fridge : comma-separated ingredients you currently have

--top : how many recipes to show (default 5)

--max-missing : maximum allowed missing ingredients (default 2)

--diet : optional diet filter, e.g. , , vegetarianvegangluten_free

If you run without :--fridge


python src/smart_recipe.py
the program will switch to interactive mode and ask you step by step.

3. JSON Format
data/recipes.json uses this schema:

{
  "recipes": [
    {
      "name": "Tomato Egg Stir-fry",
      "ingredients": ["egg", "tomato", "salt", "oil", "spring onion"],
      "tags": ["vegetarian"],
      "nutrition": {
        "calories": 350,
        "sugar": 6,
        "sodium": 450,
        "fiber": 3,
        "veggies": 2
      },
      "image_path": "images/tomato_egg.png"
    }
  ]
}
Notes:

ingredients should be lowercase because the program lowercases user input.

tags are used for .--diet

nutrition is converted to a 0–100 health index inside the program.

image_path is optional; if the file is missing, the program still runs.

4. How the Scoring Works
For each recipe, the program computes:

Coverage: how many required ingredients you already have
coverage = (# matched) / (# required)

Health score: derived from calories, sugar, sodium, fiber, and veggies
(see in Nutrition.health_score()smart_recipe.py)

Penalty for missing items

Final score (default):


score = 0.7 * coverage + 0.3 * (health / 100) - 0.05 * missing_count
Then recipes are sorted by score (high → low) and the top-N are shown.

This demonstrates: file I/O + OOP (dataclass) + CLI (argparse) + simple algorithm.

5. Notebook Demo (Optional)
The folder contains:notebooks/

smart_recipe_demo.ipynb

This notebook:

imports the same src/smart_recipe.py

loads data/recipes.json

builds a small UI with ipywidgets

shows a bar chart of the recommended recipe scores

displays dish images (if is present and file exists)image_path

To run it in Colab:


!pip install ipywidgets matplotlib --quiet
Then run the cells.

This part is for demo / Padlet screenshot.
The core marking code is still the file..py

6. Padlet Text
See for a ~100-word description you can post to the tutorial Padlet board.docs/padlet_description.txt

7. Notes for the Marker
No external DB is required; everything is local JSON.

If the folder is missing, the program will only print image paths.images/

The program has two user experiences:

CLI (required for marking)

Notebook dashboard (optional but demo-friendly)

8. License / Usage
This project is submitted as part of the COMP9001 Python Project Challenge.
You may reuse or extend it for learning or demonstration purposes.

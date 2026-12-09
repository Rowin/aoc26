from collections import Counter

with open("input_21.txt", "r") as f:
    ingredients: Counter[str] = Counter()
    allergens: dict[str, set[str]] = dict()
    for line in f.readlines():
        ingredients_string, allergens_list = line.rstrip(')\n').split(" (contains ")
        
        ingredients_list = ingredients_string.split()
        ingredients.update(ingredients_list)

        for allergen in allergens_list.split(', '):
            if allergen not in allergens:
                allergens[allergen] = set(ingredients_list)
            else:
                allergens[allergen].intersection_update(set(ingredients_list))

non_allergens = set(ingredients)
for allergen in allergens.values():
    non_allergens -= allergen

print(sum([ingredients[non_allergen] for non_allergen in non_allergens]))


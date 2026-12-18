from src.validate import forbidden_for_diet, normalize, score_recipe, true_missing, validate


def recipe(**kw):
    base = {
        "title": "Egg rice",
        "time_minutes": 15,
        "ingredients": ["egg", "rice", "soy sauce"],
        "missing_ingredients": [],
        "steps": ["Boil rice", "Fry egg", "Mix"],
    }
    base.update(kw)
    return base


AVAIL = ["eggs", "rice", "soy sauce"]


def test_normalize():
    assert normalize(" Eggs ") == "egg"
    assert normalize("tomatoes") == "tomato"
    assert normalize("berries") == "berry"
    assert normalize("couscous") == "couscous"


def test_valid_recipe_passes():
    assert validate(recipe(), AVAIL, 20) == []


def test_missing_is_set_difference():
    r = recipe(ingredients=["egg", "rice", "onion"], missing_ingredients=["onion"])
    assert true_missing(r, AVAIL) == {"onion"}
    assert validate(r, AVAIL, 20) == []


def test_undeclared_ingredient_fails():
    r = recipe(ingredients=["egg", "rice", "onion"])
    assert any("not declared missing" in v for v in validate(r, AVAIL, 20))


def test_wrongly_declared_missing_fails():
    r = recipe(missing_ingredients=["egg"])
    assert any("declared missing" in v for v in validate(r, AVAIL, 20))


def test_staples_need_no_declaration():
    r = recipe(ingredients=["egg", "rice", "salt", "water", "oil"])
    assert validate(r, AVAIL, 20) == []


def test_time_limit():
    assert any("exceeds" in v for v in validate(recipe(time_minutes=45), AVAIL, 20))


def test_diet_vegetarian_blocks_chicken():
    r = recipe(ingredients=["chicken", "rice"], missing_ingredients=["chicken"])
    assert any("diet" in v for v in validate(r, AVAIL, 20, "vegetarian"))


def test_diet_gluten_free_blocks_soy_sauce():
    assert any("diet" in v for v in validate(recipe(), AVAIL, 20, "gluten-free"))


def test_diet_word_boundary_champignon_is_not_ham():
    r = recipe(ingredients=["champignon", "rice"], missing_ingredients=["champignon"])
    assert validate(r, AVAIL, 20, "halal") == []


def test_schema_errors():
    assert validate({"title": "x"}, AVAIL, 20)
    assert validate("not a dict", AVAIL, 20)
    assert validate(recipe(steps=[]), AVAIL, 20)


def test_score_recipe():
    s = score_recipe(recipe(ingredients=["egg", "onion"], missing_ingredients=[]), AVAIL, 20, None)
    assert s["adherence"] == 0.5 and s["missing_correct"] is False and s["time_ok"] and s["diet_ok"]


# --- Edge cases (Meruert) ---

def test_halal_blocks_bacon_any_case():
    assert forbidden_for_diet("Bacon", "halal")


def test_vegan_eggplant_is_not_egg():
    assert not forbidden_for_diet("eggplant", "vegan")


def test_normalize_plural_potatoes():
    assert normalize("Potatoes") == "potato"


def test_salt_and_water_need_no_declaration():
    r = recipe(ingredients=["egg", "rice", "salt", "water"], missing_ingredients=[])
    assert validate(r, AVAIL, 20) == []


def test_peanut_butter_is_not_dairy():
    assert not forbidden_for_diet("peanut butter", "lactose-free")


def test_almond_milk_is_vegan():
    assert not forbidden_for_diet("almond milk", "vegan")


def test_black_pepper_and_olive_oil_are_staples():
    r = recipe(ingredients=["egg", "rice", "black pepper", "olive oil"], missing_ingredients=[])
    assert validate(r, AVAIL, 20) == []

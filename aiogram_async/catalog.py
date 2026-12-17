"""Order states, menus and receipt formatting."""

type Options = tuple[tuple[str, str], ...]

WAITING_FOR_PIZZA_TYPE = "waiting_for_pizza_type"
WAITING_FOR_PIZZA_SIZE = "waiting_for_pizza_size"
WAITING_FOR_DRINK = "waiting_for_drink"
FINISHED = "finished"

PIZZA_PROMPT = "Выберите пиццу"
SIZE_PROMPT = "Выберите размер"
DRINK_PROMPT = "Выберите напиток"

PIZZAS: Options = (
    ("margherita", "Маргарита"),
    ("pepperoni", "Пепперони"),
    ("four_cheese", "Четыре сыра"),
    ("hawaiian", "Гавайская"),
    ("napoletano", "Неаполетано"),
)

SIZES: Options = (
    ("small", "Маленькая (25 см)"),
    ("medium", "Средняя (33 см)"),
    ("large", "Большая (40 см)"),
)

DRINKS: Options = (
    ("juice", "Сок"),
    ("mors", "Морс"),
    ("tea", "Чай"),
    ("cola", "Кола"),
    ("none", "Без напитка"),
)


MENUS: dict[str, tuple[str, Options]] = {
    WAITING_FOR_PIZZA_TYPE: (PIZZA_PROMPT, PIZZAS),
    WAITING_FOR_PIZZA_SIZE: (SIZE_PROMPT, SIZES),
    WAITING_FOR_DRINK: (DRINK_PROMPT, DRINKS),
}


def inline_keyboard(options: Options) -> dict[str, list[list[dict[str, str]]]]:
    """Build one inline button per row."""
    return {"inline_keyboard": [[{"text": label, "callback_data": slug}] for slug, label in options]}


def format_order(order: dict[str, str]) -> str:
    """Format order function."""
    return (
        "Заказ оформлен:\n"
        f"Пицца: {_label(PIZZAS, order.get('type', ''))}\n"
        f"Размер: {_label(SIZES, order.get('size', ''))}\n"
        f"Напиток: {_label(DRINKS, order.get('drink', ''))}"
    )


def _label(options: Options, slug: str) -> str:
    """Label function."""
    for value, label in options:
        if value == slug:
            return label
    return slug

# keyboards.py
from telebot import types

def main_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🛒 Сделать заказ", callback_data="order_start"))
    kb.add(types.InlineKeyboardButton("📦 Статус заказа", callback_data="order_status"))
    kb.add(types.InlineKeyboardButton("📞 Контакты", callback_data="contacts"))
    return kb

def back_only(callback_data):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("⬅ Назад", callback_data=callback_data))
    return kb

def confirm_order():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("✅ Подтвердить заказ", callback_data="order_confirm"),
        types.InlineKeyboardButton("❌ Отменить заказ", callback_data="order_cancel")
    )
    return kb

def cancel_confirm():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("Да, отменить", callback_data="order_cancel_yes"),
        types.InlineKeyboardButton("Нет, вернуться", callback_data="order_cancel_no")
    )
    return kb

def cart_actions():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("➕ Добавить ещё", callback_data="add_more"),
        types.InlineKeyboardButton("🗑 Очистить корзину", callback_data="cart_clear")
    )
    kb.add(types.InlineKeyboardButton("🛒 Оформить заказ", callback_data="cart_checkout"))
    return kb

def categories_menu():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("Моти", callback_data="cat_moti"),
        types.InlineKeyboardButton("Цветы", callback_data="cat_flowers"),
        types.InlineKeyboardButton("Торты", callback_data="cat_cakes")
    )
    kb.add(types.InlineKeyboardButton("⬅ Назад", callback_data="back_main"))
    return kb

def admin_decision(order_code):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("✅ Принять", callback_data=f"admin_accept|{order_code}"),
        types.InlineKeyboardButton("❌ Отклонить", callback_data=f"admin_decline|{order_code}")
    )
    return kb

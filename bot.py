import random
import json
import telebot
from telebot import types
from config import TOKEN, ADMIN_ID
import database as db
import states as st
import keyboards as kb

bot = telebot.TeleBot(TOKEN)
db.init_db()

user_data = {}
admin_states = {}
user_orders = {}

def get_user(chat_id):
    if chat_id not in user_data:
        user_data[chat_id] = {
            "state": st.STATE_NONE,
            "cart": [],
            "total": 0,
            "comment": "",
            "current": {}
        }
    return user_data[chat_id]

def generate_order_code():
    return str(random.randint(100000, 999999))

# ===== /start =====
@bot.message_handler(commands=["start"])
def start(message):
    user_data.pop(message.chat.id, None)
    bot.send_message(
        message.chat.id,
        "👋 Добро пожаловать!\nВы можете оформить заказ через каталог, проверить статус или оставить отзыв.",
        reply_markup=kb.main_menu()
    )

# ===== CALLBACK HANDLER =====
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id
    data = call.data
    user = get_user(chat_id)

    # ------- Заказ через WebApp -------
    if data == "order_start":
        kb_web = types.InlineKeyboardMarkup()
        kb_web.add(types.InlineKeyboardButton(
            "💻 Открыть каталог",
            web_app=types.WebAppInfo("http://localhost:5500/index.html")  # сюда свой URL
        ))
        kb_web.add(types.InlineKeyboardButton("⬅ Назад", callback_data="back_main"))
        bot.edit_message_text(
            "Выберите способ заказа:",
            chat_id,
            call.message.message_id,
            reply_markup=kb_web
        )
        return

    # ------- Подтверждение заказа -------
    if data == "order_confirm":
        order_code = generate_order_code()
        db.create_order(
            order_code=order_code,
            user_id=chat_id,
            username=call.from_user.username or "Без username",
            items=json.dumps(user["cart"], ensure_ascii=False),
            total=user["total"],
            comment=user["comment"]
        )
        user_orders[order_code] = {
            "chat_id": chat_id,
            "items": user["cart"],
            "total": user["total"],
            "comment": user["comment"],
            "status": "На рассмотрении",
            "wait_time": None,
            "decline_reason": None
        }

        admin_text = (
            f"📥 НОВЫЙ ЗАКАЗ\n"
            f"🔢 Номер: {order_code}\n"
            f"👤 Пользователь: @{call.from_user.username}\n"
            f"🧾 Заказ:\n" + "\n".join(user["cart"]) +
            f"\n💰 Сумма: {user['total']} грн\n"
            f"📝 Комментарий: {user['comment']}"
        )

        bot.send_message(ADMIN_ID, admin_text, reply_markup=kb.admin_decision(order_code))
        bot.edit_message_text(
            f"✅ Заказ отправлен!\n🔢 Номер: {order_code}\nСтатус: На рассмотрении",
            chat_id, call.message.message_id, reply_markup=kb.main_menu()
        )
        user_data.pop(chat_id, None)
        return

    # ------- Админ: принять/отклонить -------
    if data.startswith("admin_accept|"):
        order_code = data.split("|")[1]
        admin_states[chat_id] = {"action": "accept", "order_code": order_code}
        bot.send_message(chat_id, f"Напишите время ожидания для заказа {order_code}:")
        return

    if data.startswith("admin_decline|"):
        order_code = data.split("|")[1]
        admin_states[chat_id] = {"action": "decline", "order_code": order_code}
        bot.send_message(chat_id, f"Напишите причину отклонения заказа {order_code}:")
        return

# ===== Ввод админа =====
@bot.message_handler(func=lambda m: m.chat.id in admin_states)
def admin_text_handler(message):
    chat_id = message.chat.id
    state = admin_states[chat_id]

    if state["action"] == "accept":
        wait_time = message.text
        order_code = state["order_code"]
        row = db.get_order_by_code(order_code)
        if row:
            user_id = row[1]
            bot.send_message(user_id, f"✅ Ваш заказ {order_code} принят.\n⏱ Ожидаемое время: {wait_time}")
            db.update_order_status(order_code, status="Принят", wait_time=wait_time)
        bot.send_message(chat_id, f"Уведомление клиенту отправлено.")
        admin_states.pop(chat_id)
        return

    if state["action"] == "decline":
        reason = message.text
        order_code = state["order_code"]
        db.update_order_status(order_code, status="Отклонён", reason=reason)
        bot.send_message(chat_id, f"Причина сохранена. Клиент узнает её только по кнопке.")
        admin_states.pop(chat_id)
        return

# ===== Текстовые сообщения пользователя =====
@bot.message_handler(func=lambda m: True)
def text_handler(message):
    chat_id = message.chat.id
    user = get_user(chat_id)

    if user["state"] == st.STATE_ADD_COMMENT:
        user["comment"] = message.text
        user["state"] = st.STATE_CONFIRM_ORDER
        text = "🧾 Проверьте заказ:\n" + "\n".join(user["cart"])
        text += f"\n💰 Итого: {user['total']} грн\n📝 Комментарий: {user['comment']}"
        bot.send_message(chat_id, text, reply_markup=kb.confirm_order())
        return

    bot.send_message(chat_id, "Используйте кнопки 👇", reply_markup=kb.main_menu())

# ===== ЗАПУСК =====
print("Бот запущен")
bot.infinity_polling()






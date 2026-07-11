import asyncio

from urllib.parse import quote

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CopyTextButton
)

from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN, BOT_USERNAME, ADMIN_ID, MODERATOR_IDS

from database import (
    create_tables,
    get_user,
    create_user,
    get_user_by_code,
    set_session,
    get_session,
    delete_session,
    save_reply,
    get_reply_sender,
    save_message,
    get_last_message,
    mark_deleted,
    get_menu_message
)


bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    )
)


dp = Dispatcher()
async def get_username(user_id):

    try:
        chat = await bot.get_chat(user_id)

        if chat.username:
            return chat.username

        return str(user_id)

    except:
        return str(user_id)


def main_keyboard(code):

    link = f"https://t.me/{BOT_USERNAME}?start={code}"

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📋 Скопировать ссылку",
                    copy_text=CopyTextButton(text=link)
                )
            ],
            [
                InlineKeyboardButton(
                    text="📤 Разослать друзьям",
                    url=f"https://t.me/share/url?url={quote(link)}&text={quote('Задай мне анонимный вопрос 😈')}"
                )
            ]
        ]
    )



def cancel_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❌ Отмена",
                    callback_data="cancel"
                )
            ]
        ]
    )


async def send_media_log(chat_id, message, sender_username, target, receiver_username, text):
    caption = f"""
📨 <b>Новый лог</b>


👤 Отправитель:
@{sender_username}


👤 Получатель:
@{receiver_username}


📝 Сообщение:

<blockquote>
{text}
</blockquote>
"""
    if message.photo:

        await bot.send_photo(
            chat_id,
            message.photo[-1].file_id,
            caption=caption
        )


    elif message.video:

        await bot.send_video(
            chat_id,
            message.video.file_id,
            caption=caption
        )


    elif message.voice:

        await bot.send_voice(
            chat_id,
            message.voice.file_id,
            caption=caption
        )


    elif message.video_note:

        await bot.send_video_note(
            chat_id,
            message.video_note.file_id
        )

        await bot.send_message(
            chat_id,
            caption
        )


    elif message.audio:

        await bot.send_audio(
            chat_id,
            message.audio.file_id,
            caption=caption
        )


    elif message.document:

        await bot.send_document(
            chat_id,
            message.document.file_id,
            caption=caption
        )


    elif message.sticker:

        await bot.send_sticker(
            chat_id,
            message.sticker.file_id
        )

        await bot.send_message(
            chat_id,
            caption
        )

def after_send_keyboard():

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💬 Написать ещё",
                    callback_data="write_more"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🗑 Удалить сообщение",
                    callback_data="delete_message"
                )
            ]
        ]
    )

async def send_logs(
    sender_username,
    receiver,
    receiver_username,
    text
):

    # ограниченный лог модеру

    if receiver in MODERATOR_IDS:
        await bot.send_message(
            receiver,
            f"""
📨 <b>Новое сообщение тебе</b>

👤 Отправитель:
@{sender_username}

<blockquote>
{text}
</blockquote>
"""
        )

async def send_write_menu(message, target):

    sent = await message.answer(
        """
🚀 Здесь можно отправить анонимное сообщение человеку, который опубликовал эту ссылку.

🖊 Напишите сюда всё, что хотите ему передать, и через несколько секунд он получит ваше сообщение, но не будет знать от кого.

Отправить можно фото, видео, 💬 текст, 🔊 голосовые, 📷 видеосообщения (кружки), а также ✨ стикеры.
        """,
        reply_markup=cancel_keyboard()
    )


    set_session(
        message.from_user.id,
        target,
        sent.message_id
    )

def get_message_content(message):

    if message.text:
        return message.text

    if message.photo:
        return "📷 Фото"

    if message.video:
        return "🎬 Видео"

    if message.voice:
        return "🎤 Голосовое сообщение"

    if message.audio:
        return "🎵 Аудио"

    if message.video_note:
        return "⭕ Видеосообщение"

    if message.sticker:
        return f"✨ Стикер: {message.sticker.emoji or ''}"

    if message.document:
        return "📎 Файл"

    return "📎 Медиа сообщение"


@dp.message(CommandStart())
async def start(message: types.Message):

    args = message.text.split()

    user_id = message.from_user.id
    delete_session(user_id)

    username = message.from_user.username or str(user_id)



    if len(args) > 1:

        owner = get_user_by_code(args[1])

        if owner:

            await send_write_menu(
                message,
                owner[1]
            )

            return



    user = get_user(user_id)


    if not user:

        code = create_user(
            user_id,
            username
        )

    else:

        code = user[3]



    link = f"https://t.me/{BOT_USERNAME}?start={code}"



    await message.answer(
        f"""
👋 Твоя анонимная ссылка готова 😈

<blockquote>
{link}
</blockquote>

Отправляй её друзьям и получай сообщения 💌
        """,
        reply_markup=main_keyboard(code)
    )





@dp.callback_query(F.data=="cancel")
async def cancel(callback):

    delete_session(
        callback.from_user.id
    )


    await callback.message.delete()

    await callback.answer()





@dp.callback_query(F.data=="write_more")
async def write_more(callback):

    last = get_last_message(
        callback.from_user.id
    )

    target = None

    if last:
        target = last[3]


    if not target:

        await callback.answer(
            "❌ Сессия не найдена",
            show_alert=True
        )

        return


    try:

        await callback.message.delete()

    except:

        pass


    menu = await bot.send_message(

        callback.from_user.id,

        """
🚀 Здесь можно отправить анонимное сообщение человеку, который опубликовал эту ссылку.

🖊 Напишите сюда всё, что хотите ему передать, и через несколько секунд он получит ваше сообщение, но не будет знать от кого.

Отправить можно фото, видео, 💬 текст, 🔊 голосовые, 📷 видеосообщения (кружки), а также ✨ стикеры.
        """,

        reply_markup=cancel_keyboard()

    )


    set_session(

        callback.from_user.id,

        target,

        menu.message_id

    )


    await callback.answer()
@dp.callback_query(F.data=="delete_message")
async def delete_message(callback):

    data = get_last_message(
        callback.from_user.id
    )


    if data:

        msg_id = data[0]

        receiver = data[3]

        receiver_msg = data[5]



        try:

            await bot.delete_message(
                receiver,
                receiver_msg
            )

        except:

            pass



        await bot.send_message(

            ADMIN_ID,

            f"""
🗑 <b>Удаление сообщения</b>


👤 @{data[2]} удалил сообщение у 👤 @{data[4]}


<blockquote>
{data[6]}
</blockquote>
"""
        )



        mark_deleted(msg_id)



    await callback.message.edit_text(
        "🗑 Сообщение удалено!"
    )


    await callback.answer()







@dp.message()
async def messages(message: types.Message):

    user_id = message.from_user.id

    sender_username = message.from_user.username or str(user_id)



        # =========================
    # СВАЙП ОТВЕТ
    # =========================
# СВАЙП ОТВЕТ
# =========================

    if message.reply_to_message:

        sender = get_reply_sender(
            message.reply_to_message.message_id
        )

        if sender:

            text = get_message_content(message)

            receiver_username = await get_username(sender)

            sent = await bot.send_message(
                sender,

                f"""
📩 <b>У тебя новое сообщение!</b>

<blockquote>
{text}
</blockquote>

↩️ <i>Свайпни для ответа</i>
"""
            )


            save_message(
                user_id,
                sender_username,

                sender,
                receiver_username,

                sent.message_id,

                text
            )


            save_reply(
                sent.message_id,
                user_id
            )


            # очищаем сессию,
            # чтобы следующее сообщение не ушло этому же человеку
            delete_session(user_id)


            # лог только для свайп-ответа
            await send_media_log(
                ADMIN_ID,
                message,
                sender_username,
                sender,
                receiver_username,
                text
            )
            await send_logs(
                sender_username,
                sender,
                receiver_username,
                text
            )


            await message.answer(
                "✅ Сообщение отправлено, ожидайте ответ! 😈",
                reply_markup=after_send_keyboard()
            )


        return
    # =========================
    # АНОНИМНОЕ СООБЩЕНИЕ
    # =========================


    session = get_session(user_id)


    if session:
        target = session[0]
        menu_id = session[1]
    else:
        target = None
        menu_id = None


    if target:


        text = get_message_content(message)
        caption = f"""
📩 <b>У тебя новое сообщение!</b>

<blockquote>
{text}
</blockquote>

↩️ <i>Свайпни для ответа</i>
"""


        receiver_username = await get_username(target)



        caption = f"""
📩 <b>У тебя новое сообщение!</b>

<blockquote>
{text}
</blockquote>

↩️ <i>Свайпни для ответа</i>
"""


        if message.text:


            sent = await bot.send_message(
                target,

                f"""
📩 <b>У тебя новое сообщение!</b>

<blockquote>
{text}
</blockquote>

↩️ <i>Свайпни для ответа</i>
"""
            )


        elif message.photo:


            sent = await bot.send_photo(
                target,
                message.photo[-1].file_id,
                caption=caption
            )


        elif message.video:


            sent = await bot.send_video(
                target,
                message.video.file_id,
                caption=caption
            )


        elif message.voice:


            sent = await bot.send_voice(
                target,
                message.voice.file_id,
                caption=caption
            )


        elif message.video_note:


            sent = await bot.send_video_note(
                target,
                message.video_note.file_id
            )


        elif message.audio:


            sent = await bot.send_audio(
                target,
                message.audio.file_id,
                caption=caption
            )


        elif message.document:


            sent = await bot.send_document(
                target,
                message.document.file_id,
                caption=caption
            )


        elif message.sticker:


            sent = await bot.send_sticker(
                target,
                message.sticker.file_id
            )


        else:


            sent = await bot.send_message(
                target,
                caption
            )



        save_message(

            user_id,
            sender_username,

            target,
            receiver_username,

            sent.message_id,

            text
        )



        save_reply(
            sent.message_id,
            user_id
        )
        delete_session(user_id)


                # сохраняем возможность ответить

        save_reply(
            sent.message_id,
            user_id
        )


        delete_session(user_id)


        await send_media_log(
            ADMIN_ID,
            message,
            sender_username,
            target,
            receiver_username,
            text
        )

        await send_logs(
            sender_username,
            target,
            receiver_username,
            text
        )


        if menu_id:

            try:

                await bot.delete_message(
                    user_id,
                    menu_id
                )

            except:

                pass



        try:

            await message.delete()

        except:

            pass



        await message.answer(
            "✅ Сообщение отправлено, ожидайте ответ! 😈",
            reply_markup=after_send_keyboard()
        )


        return



    # =========================
    # ОБЫЧНОЕ СООБЩЕНИЕ БОТУ
    # =========================
    if message.reply_to_message:
        return


    text = get_message_content(message)



    await bot.send_message(

        ADMIN_ID,

        f"""
📥 <b>Сообщение боту</b>


👤 Пользователь:
@{sender_username}


<blockquote>
{text}
</blockquote>
"""
    )







async def main():

    create_tables()

    print("Бот запущен 🚀")

    await dp.start_polling(bot)





if __name__=="__main__":

    asyncio.run(main())
from __future__ import annotations

from typing import Any

TEXTS: dict[str, dict[str, str]] = {
    "ru": {
        "main_title": "🏠 <b>Лила</b>\nигра самопознания",
        "main_body": (
            "Поле из 72 клеток — как карта внутренних состояний: "
            "от плотных и тяжёлых к более тонким и светлым.\n\n"
            "Чтобы войти в игру, нужна <b>шестёрка</b> на кубике. "
            "Дальше — шаг за шагом, со стрелами вверх и ловушками вниз.\n\n"
            "Цель пути — точно прийти на клетку <b>68 · Космическое сознание</b>.\n\n"
            "Выбери, с чего начать.\n\n"
            "<i>Твой ответ используется только для персонализации игры внутри бота и никому не передаётся.</i>"
        ),
        "btn_play": "🎲 Играть",
        "btn_about": "📖 Что такое Лила",
        "btn_path": "🧘 Мой путь",
        "btn_shop": "💎 Купить броски",
        "btn_settings": "⚙️ Настройки",
        "btn_profile": "👤 Профиль",
        "btn_home": "🏠 Главное меню",
        "btn_back": "⬅️ Назад",
        "btn_roll_need_six": "🎲 Бросить кубик (нужна 6)",
        "btn_roll": "🎲 Бросить кубик",
        "btn_new_path": "🌿 Начать новый путь",
        "btn_remind_on": "🔔 Напоминания: вкл",
        "btn_remind_off": "🔕 Напоминания: выкл",
        "btn_set_time": "🕒 Время напоминания",
        "btn_edit_intention": "✏️ Изменить свой вопрос",
        "btn_reset_game": "🔄 Сбросить игру",
        "btn_reset_yes": "Да, сбросить",
        "btn_reset_no": "Нет, оставить",
        "btn_cosmic": "🌌 Космический анализ",
        "intention_prompt": (
            "Прежде чем начать, сформулируй один вопрос или тему, с которой ты сейчас в игру заходишь.\n\n"
            "Это может быть что угодно — отношения, работа, решение, которое ты откладываешь, "
            "или просто «как мне сейчас быть с собой». Чем честнее вопрос — тем точнее будет откликаться игра.\n\n"
            "Напиши его прямо в чат, одним сообщением.\n\n"
            "<i>Твой ответ используется только для персонализации игры внутри бота и никому не передаётся.</i>"
        ),
        "intention_confirm": (
            "Принято. Буду держать это в фокусе на протяжении твоего пути.\n\n"
            "Теперь можешь бросить кубик."
        ),
        "intention_too_short": "Напиши чуть подробнее — хотя бы несколько слов одним сообщением.",
        "intention_too_long": "Сожми вопрос, пожалуйста: до 800 символов хватит.",
        "roll_llm_header": "Ты перешёл на клетку номер: <b>{cell}</b>",
        "roll_cell_number": "Ты перешёл на клетку номер: <b>{cell}</b>",
        "roll_dice_line": "Кубик: <b>{dice}</b>",
        "roll_prev_cell": "Предыдущая клетка: <b>{cell}</b>",
        "roll_prev_outside": "Предыдущая клетка: у порога",
        "roll_moved_to": "Ты перешёл на клетку номер: <b>{cell}</b>",
        "roll_still_on": "Ты остаёшься на клетке номер: <b>{cell}</b>",
        "roll_snake": "Ты ступил на клетку <b>{src}</b> — змея сбросила вниз.",
        "roll_arrow_lift": "Ты ступил на клетку <b>{src}</b> — стрела подняла выше.",
        "btn_lang_ru": "Русский",
        "btn_lang_en": "English",
        "about_title": "📖 <b>Что такое Лила</b>",
        "about_body": (
            "Лила — настольная игра-путешествие по карте состояний сознания. "
            "72 клетки лежат на восьми уровнях: внизу — более плотные, «земные» переживания, "
            "наверху — более тонкие и светлые.\n\n"
            "<b>Как идут ходы</b>\n"
            "• Сначала нужно выбросить <b>6</b> — это ключ входа. Попытки до шестёрки бесплатные и не тратят броски.\n"
            "• После входа каждый ход сдвигает тебя вперёд на выпавшее число. Три бесплатных броска обновляются раз в неделю.\n"
            "• На части клеток есть <b>стрелы</b>: они переносят к более высокому состоянию.\n"
            "• На других — <b>ловушки</b>: откат к более тяжёлому состоянию. Это не наказание, а часть карты.\n\n"
            "<b>Клетка 68</b>\n"
            "Путь завершается, только если ты попадаешь на неё <i>точно</i>. "
            "Если перескакиваешь на 69–72, путь «застревает»: нужно выбросить точное число, "
            "чтобы вернуться ровно на 68.\n\n"
            "После каждого хода бот покажет состояние клетки и мягкий вопрос. "
            "Отвечать вслух не обязательно — достаточно короткой внутренней паузы.\n\n"
            "Это игра внимания, а не диагноз и не предсказание."
        ),
        "play_not_entered": (
            "🎲 <b>Порог игры</b>\n\n"
            "Ты ещё не на поле. Чтобы начать путь, нужна <b>шестёрка</b>.\n"
            "Пока она не выпадет, броски не списываются."
        ),
        "play_entry_free": "\n\nПопытки входа бесплатны, пока не выпадет 6.",
        "play_in_game": (
            "🎲 <b>Твой ход</b>\n\n"
            "Клетка <b>{cell}</b> · {title}\n"
            "Уровень {level} из 8\n\n"
            "{meaning}"
        ),
        "play_stuck_hint": "\n\n⏳ Ты застрял(а) после клетки 68. Чтобы вернуться в центр, нужна <b>{needed}</b> на кубике.",
        "play_won_short": "\n\n✨ Ты у клетки 68. Путь этого круга завершён. Можно остаться в тишине или начать новый.",
        "play_rolls_left": "\n\nБросков осталось: {rolls_line}",
        "rolls_line_free_paid": "{free} бесплатных, {paid} купленных",
        "rolls_line_unlimited": "безлимит до {date}",
        "rolls_line_unlimited_and": "{base} · безлимит до {date}",
        "rolls_line_admin": "безлимит · админ",
        "dice_result": "{emoji} Выпало: <b>{dice}</b>",
        "roll_miss_entry": (
            "Пока не шестёрка — ты всё ещё у порога. Эта попытка бесплатная: вход просит точности, а не спешки."
        ),
        "roll_entered": "Шестёрка открыла поле.\n\n{meaning}",
        "roll_moved": "Уровень {level} из 8\n\n{meaning}",
        "roll_arrow_up": "⬆️ Стрела: с клетки {src} ты перенёсся выше — к более тонкому состоянию.",
        "roll_arrow_down": "⬇️ Змея: с клетки {src} путь спустился к более плотному состоянию.",
        "roll_stayed_board": "Ход не уместился на поле (дальше клетки 72 нет). Ты остаёшься на месте.",
        "roll_stayed_stuck": "Число не то, что нужно для возврата на 68. Ты остаёшься на клетке {cell}. Нужна <b>{needed}</b>.",
        "roll_won": (
            "✨ Космическое сознание\n\n"
            "{meaning}\n\n"
            "Ты пришёл(-ла) точно в центр поля. Это не конец жизни — это завершение круга."
        ),
        "roll_already_won": "Этот круг уже завершён. Можно начать новый путь, когда будешь готов(а).",
        "paywall_title": "💎 <b>Бесплатные броски закончились</b>",
        "paywall_body": (
            "Твои бесплатные броски на этой неделе закончились. Они обновятся через семь дней.\n\n"
            "Дальше путь можно продолжить пакетом бросков или безлимитом на 30 дней. "
            "Оплата — звёздами Telegram, внутри чата."
        ),
        "shop_title": "💎 <b>Купить броски</b>",
        "shop_body": (
            "Выбери пакет. После оплаты броски сразу появятся в профиле.\n\n"
            "Оплата звёздами Telegram (Stars)."
        ),
        "btn_pkg_rolls_5": "5 бросков · {stars} ⭐",
        "btn_pkg_rolls_15": "15 бросков · {stars} ⭐",
        "btn_pkg_unlimited_30d": "Безлимит 30 дней · {stars} ⭐",
        "pkg_rolls_5_title": "5 бросков Лилы",
        "pkg_rolls_5_desc": "Пакет из 5 бросков кубика для продолжения пути.",
        "pkg_rolls_15_title": "15 бросков Лилы",
        "pkg_rolls_15_desc": "Пакет из 15 бросков кубика — спокойный запас на несколько сессий.",
        "pkg_unlimited_30d_title": "Безлимит на 30 дней",
        "pkg_unlimited_30d_desc": "Неограниченные броски кубика в течение 30 дней.",
        "pay_success": "Оплата прошла. Броски начислены.{extra}\n\nМожно возвращаться к игре.",
        "pay_unlimited_until": "\nБезлимит активен до {date}.",
        "pay_already_processed": "Этот платёж уже был учтён. Баланс в порядке.",
        "path_title": "🧘 <b>Мой путь</b>",
        "path_not_started": "Путь ещё не начат: шестёрка пока не выпала.\nПервая попытка входа — и ты уже в истории бросков.",
        "path_body": (
            "Текущая клетка: <b>{cell} · {title}</b>\n"
            "Уровень {level} из 8\n"
            "Начало пути: {started}\n"
            "Завершённых кругов: {completed}"
        ),
        "path_history": "\n\n<b>Последние броски</b>\n{lines}",
        "path_history_empty": "\n\nПока нет записанных бросков.",
        "path_history_line": "• {when} · кубик {dice} · {before} → {after}",
        "path_analysis_title": "🌌 <b>Космический разбор пути</b>",
        "path_analysis_need_rolls": (
            "Пока мало следов на поле — небу не из чего складывать созвездие.\n"
            "Сделай несколько ходов, и тогда можно будет увидеть рисунок."
        ),
        "path_analysis_fail": "Сейчас разбор не собрался. Попробуй ещё раз чуть позже.",
        "reset_confirm": (
            "Сбросить текущую партию?\n\n"
            "Ты вернёшься к порогу: клетка сбросится, история ходов этой партии очистится. "
            "Купленные броски и безлимит останутся. Твой вопрос сохранится — его можно изменить отдельно."
        ),
        "reset_done": "Партия сброшена. Можно начинать путь заново — с порога и с чистого поля.",
        "profile_title": "👤 <b>Профиль</b>",
        "profile_body": (
            "Бесплатных бросков: <b>{free}</b>\n"
            "Купленных бросков: <b>{paid}</b>\n"
            "Безлимит: {unlimited}\n"
            "Бесплатные обновляются раз в неделю: <b>{refill}</b>\n"
            "Напоминания: {reminders}\n"
            "Язык: {language}"
        ),
        "unlimited_no": "нет",
        "unlimited_until": "до {date}",
        "unlimited_admin": "без ограничений (админ)",
        "yes": "вкл",
        "no": "выкл",
        "settings_title": "⚙️ <b>Настройки</b>",
        "settings_body": (
            "Напоминания: <b>{reminders}</b>\n"
            "Время напоминания: <b>{hour}:00</b> ({tz})\n"
            "Язык: <b>{language}</b>\n\n"
            "Напоминание приходит, если ты не бросал(а) кубик больше суток."
        ),
        "settings_ask_time": (
            "Напиши час напоминания числом от <b>0</b> до <b>23</b>.\n"
            "Время считается по поясу <b>{tz}</b>.\n\n"
            "Чтобы отменить — нажми «Главное меню»."
        ),
        "settings_time_ok": "Готово. Напоминание около <b>{hour}:00</b> ({tz}).",
        "settings_time_bad": "Нужно целое число от 0 до 23. Попробуй ещё раз или открой меню.",
        "lang_name_ru": "русский",
        "lang_name_en": "English",
        "reminder_text": (
            "🌿 Тихое напоминание: поле Лилы ждёт, когда будет минутка.\n"
            "Не обязательно идти далеко — один бросок уже считается шагом."
        ),
        "admin_denied": "Нет доступа.",
        "admin_body": (
            "<b>Админ</b>\n\n"
            "Пользователей: <b>{users}</b>\n"
            "Выручка Stars за 7 дней: <b>{stars_7d}</b>\n"
            "Выручка Stars за всё время: <b>{stars_all}</b>"
        ),
        "error_generic": "Что-то пошло не так. Попробуй открыть главное меню ещё раз.",
        "cell_outside": "у порога",
    },
    "en": {
        "main_title": "🏠 <b>Leela</b>\na game of self-inquiry",
        "main_body": (
            "A board of 72 cells — a map of inner states, "
            "from dense and heavy to subtle and bright.\n\n"
            "To enter, you need a <b>six</b>. Then you move step by step, "
            "with arrows up and traps down.\n\n"
            "The aim is to land <b>exactly</b> on cell <b>68 · Cosmic consciousness</b>.\n\n"
            "Choose where to begin.\n\n"
            "<i>Your answer is used only to personalize the game inside this bot and is not shared with anyone.</i>"
        ),
        "btn_play": "🎲 Play",
        "btn_about": "📖 What is Leela",
        "btn_path": "🧘 My path",
        "btn_shop": "💎 Buy rolls",
        "btn_settings": "⚙️ Settings",
        "btn_profile": "👤 Profile",
        "btn_home": "🏠 Main menu",
        "btn_back": "⬅️ Back",
        "btn_roll_need_six": "🎲 Roll (need a 6)",
        "btn_roll": "🎲 Roll the die",
        "btn_new_path": "🌿 Start a new path",
        "btn_remind_on": "🔔 Reminders: on",
        "btn_remind_off": "🔕 Reminders: off",
        "btn_set_time": "🕒 Reminder time",
        "btn_edit_intention": "✏️ Change your question",
        "btn_reset_game": "🔄 Reset the game",
        "btn_reset_yes": "Yes, reset",
        "btn_reset_no": "No, keep it",
        "btn_cosmic": "🌌 Cosmic reading",
        "intention_prompt": (
            "Before you begin, name one question or theme you are bringing into the game.\n\n"
            "It can be anything — a relationship, work, a decision you keep postponing, "
            "or simply “how do I meet myself right now”. The more honest the question, "
            "the more precisely the board can answer.\n\n"
            "Write it here, in one message.\n\n"
            "<i>Your answer is used only to personalize the game inside this bot and is not shared with anyone.</i>"
        ),
        "intention_confirm": (
            "Got it. I will keep this in focus along your path.\n\n"
            "You can roll the die now."
        ),
        "intention_too_short": "A little more, please — a few words in one message is enough.",
        "intention_too_long": "Please shorten it to 800 characters.",
        "roll_llm_header": "You moved to cell number: <b>{cell}</b>",
        "roll_cell_number": "You moved to cell number: <b>{cell}</b>",
        "roll_dice_line": "Die: <b>{dice}</b>",
        "roll_prev_cell": "Previous cell: <b>{cell}</b>",
        "roll_prev_outside": "Previous cell: at the threshold",
        "roll_moved_to": "You moved to cell number: <b>{cell}</b>",
        "roll_still_on": "You stay on cell number: <b>{cell}</b>",
        "roll_snake": "You stepped on cell <b>{src}</b> — a snake dropped you down.",
        "roll_arrow_lift": "You stepped on cell <b>{src}</b> — an arrow lifted you up.",
        "btn_lang_ru": "Русский",
        "btn_lang_en": "English",
        "about_title": "📖 <b>What is Leela</b>",
        "about_body": (
            "Leela is a board journey across a map of consciousness. "
            "72 cells sit on eight levels: denser, earthly states below, "
            "subtler and brighter ones above.\n\n"
            "<b>How turns work</b>\n"
            "• First you need a <b>6</b> — the key to enter. Attempts until that six are free.\n"
            "• After entry, each roll moves you forward by that many cells. Three free rolls refresh once a week.\n"
            "• Some cells have <b>arrows</b> that lift you to a higher state.\n"
            "• Others have <b>traps</b> that slide you down. Not a punishment — part of the map.\n\n"
            "<b>Cell 68</b>\n"
            "The path completes only if you land on it <i>exactly</i>. "
            "If you overshoot to 69–72, you wait for the exact number that returns you to 68.\n\n"
            "After each roll you get a short reading and a gentle question. "
            "You don't have to type an answer — a pause is enough.\n\n"
            "This is a game of attention, not a diagnosis or a prediction."
        ),
        "play_not_entered": (
            "🎲 <b>The threshold</b>\n\n"
            "You are not on the board yet. You need a <b>six</b> to begin.\n"
            "Until it appears, rolls are not deducted."
        ),
        "play_entry_free": "\n\nEntry attempts are free until you roll a 6.",
        "play_in_game": (
            "🎲 <b>Your turn</b>\n\n"
            "Cell <b>{cell}</b> · {title}\n"
            "Level {level} of 8\n\n"
            "{meaning}"
        ),
        "play_stuck_hint": "\n\n⏳ You overshot 68. To return to the centre, you need a <b>{needed}</b>.",
        "play_won_short": "\n\n✨ You are on cell 68. This circle is complete. Rest here, or begin a new path.",
        "play_rolls_left": "\n\nRolls left: {rolls_line}",
        "rolls_line_free_paid": "{free} free, {paid} paid",
        "rolls_line_unlimited": "unlimited until {date}",
        "rolls_line_unlimited_and": "{base} · unlimited until {date}",
        "rolls_line_admin": "unlimited · admin",
        "dice_result": "{emoji} Rolled: <b>{dice}</b>",
        "roll_miss_entry": "Not a six yet — you remain at the threshold. This attempt is free.",
        "roll_entered": "A six opened the board.\n\n{meaning}",
        "roll_moved": "Level {level} of 8\n\n{meaning}",
        "roll_arrow_up": "⬆️ Arrow: from cell {src} you moved higher — to a subtler state.",
        "roll_arrow_down": "⬇️ Snake: from cell {src} the path slid to a denser state.",
        "roll_stayed_board": "That roll would leave the board (there is no cell beyond 72). You stay put.",
        "roll_stayed_stuck": "Not the number needed to return to 68. You stay on cell {cell}. Need <b>{needed}</b>.",
        "roll_won": (
            "✨ Cosmic consciousness\n\n"
            "{meaning}\n\n"
            "You arrived exactly at the centre. Not an end of life — a completed circle."
        ),
        "roll_already_won": "This circle is already complete. You can start a new path when you are ready.",
        "paywall_title": "💎 <b>Free rolls are used up</b>",
        "paywall_body": (
            "Your free rolls for this week are used up. They refresh in seven days.\n\n"
            "You can continue with a pack of rolls or a 30-day unlimited pass. "
            "Pay with Telegram Stars, right in the chat."
        ),
        "shop_title": "💎 <b>Buy rolls</b>",
        "shop_body": "Choose a pack. Rolls are added to your profile right after payment.\n\nPaid with Telegram Stars.",
        "btn_pkg_rolls_5": "5 rolls · {stars} ⭐",
        "btn_pkg_rolls_15": "15 rolls · {stars} ⭐",
        "btn_pkg_unlimited_30d": "Unlimited 30 days · {stars} ⭐",
        "pkg_rolls_5_title": "5 Leela rolls",
        "pkg_rolls_5_desc": "A pack of 5 dice rolls to continue the path.",
        "pkg_rolls_15_title": "15 Leela rolls",
        "pkg_rolls_15_desc": "A pack of 15 dice rolls — a calm reserve for several sessions.",
        "pkg_unlimited_30d_title": "Unlimited for 30 days",
        "pkg_unlimited_30d_desc": "Unlimited dice rolls for 30 days.",
        "pay_success": "Payment received. Rolls have been added.{extra}\n\nYou can return to the game.",
        "pay_unlimited_until": "\nUnlimited is active until {date}.",
        "pay_already_processed": "This payment was already applied. Your balance is fine.",
        "path_title": "🧘 <b>My path</b>",
        "path_not_started": "The path has not begun: no six yet.\nThe first entry attempt already belongs to your roll history.",
        "path_body": (
            "Current cell: <b>{cell} · {title}</b>\n"
            "Level {level} of 8\n"
            "Path started: {started}\n"
            "Completed circles: {completed}"
        ),
        "path_history": "\n\n<b>Recent rolls</b>\n{lines}",
        "path_history_empty": "\n\nNo rolls recorded yet.",
        "path_history_line": "• {when} · die {dice} · {before} → {after}",
        "path_analysis_title": "🌌 <b>Cosmic reading of the path</b>",
        "path_analysis_need_rolls": (
            "There are still too few traces on the board to draw a constellation.\n"
            "Take a few turns, then the pattern can be seen."
        ),
        "path_analysis_fail": "The reading did not come together just now. Try again in a moment.",
        "reset_confirm": (
            "Reset this game?\n\n"
            "You return to the threshold: the cell is cleared and this game’s roll history is erased. "
            "Paid rolls and unlimited stay. Your question is kept — you can change it separately."
        ),
        "reset_done": "The game is reset. You can begin again from the threshold, on a clear board.",
        "profile_title": "👤 <b>Profile</b>",
        "profile_body": (
            "Free rolls: <b>{free}</b>\n"
            "Paid rolls: <b>{paid}</b>\n"
            "Unlimited: {unlimited}\n"
            "Free rolls refresh weekly: <b>{refill}</b>\n"
            "Reminders: {reminders}\n"
            "Language: {language}"
        ),
        "unlimited_no": "none",
        "unlimited_until": "until {date}",
        "unlimited_admin": "unlimited (admin)",
        "yes": "on",
        "no": "off",
        "settings_title": "⚙️ <b>Settings</b>",
        "settings_body": (
            "Reminders: <b>{reminders}</b>\n"
            "Reminder hour: <b>{hour}:00</b> ({tz})\n"
            "Language: <b>{language}</b>\n\n"
            "A reminder is sent if you have not rolled for more than a day."
        ),
        "settings_ask_time": (
            "Send the reminder hour as a number from <b>0</b> to <b>23</b>.\n"
            "Time is in <b>{tz}</b>.\n\n"
            "To cancel, tap Main menu."
        ),
        "settings_time_ok": "Done. Reminder around <b>{hour}:00</b> ({tz}).",
        "settings_time_bad": "Please send a whole number from 0 to 23, or open the menu.",
        "lang_name_ru": "русский",
        "lang_name_en": "English",
        "reminder_text": (
            "🌿 A quiet note: the Leela board is here when you have a minute.\n"
            "You do not need to go far — one roll already counts as a step."
        ),
        "admin_denied": "Access denied.",
        "admin_body": (
            "<b>Admin</b>\n\n"
            "Users: <b>{users}</b>\n"
            "Stars revenue (7 days): <b>{stars_7d}</b>\n"
            "Stars revenue (all time): <b>{stars_all}</b>"
        ),
        "error_generic": "Something went wrong. Please open the main menu again.",
        "cell_outside": "at the threshold",
    },
}

DICE_EMOJI = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}


def t(lang: str, key: str, **kwargs: Any) -> str:
    pack = TEXTS.get(lang) or TEXTS["ru"]
    template = pack.get(key) or TEXTS["ru"][key]
    if kwargs:
        return template.format(**kwargs)
    return template

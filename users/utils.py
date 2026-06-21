def format_gamification_messages(result: dict | None, default_message: str = "") -> list[str]:
    messages_list = []
    if default_message:
        messages_list.append(default_message)

    if not result:
        return messages_list

    # Повышение уровня
    if result.get("level_up"):
        messages_list.append(f"Поздравляем! Ваш уровень повысился до {result.get('current_level')}.")

    # Новые достижения
    for ach in result.get("unlocked_achievements", []):
        messages_list.append(f"Получено достижение: {ach['name']} (+{ach['reward_points']} очков)")

    # Выполненные задания
    for quest in result.get("completed_quests", []):
        messages_list.append(f"Задание выполнено: {quest['name']} (+{quest['reward_points']} очков)")

    return messages_list
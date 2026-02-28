"""Hebrew time logic - ported from JavaScript."""

# Hours (feminine form, 1-12)
HOURS = {
    1: 'אַחַת',
    2: 'שְׁתַּיִם',
    3: 'שָׁלוֹשׁ',
    4: 'אַרְבַּע',
    5: 'חָמֵשׁ',
    6: 'שֵׁשׁ',
    7: 'שֶׁבַע',
    8: 'שְׁמוֹנֶה',
    9: 'תֵּשַׁע',
    10: 'עֶשֶׂר',
    11: 'אַחַת עֶשְׂרֵה',
    12: 'שְׁתֵּים עֶשְׂרֵה'
}

# "To" hours (with lamed prefix)
TO_HOURS = {
    1: 'לְאַחַת',
    2: 'לִשְׁתַּיִם',
    3: 'לְשָׁלוֹשׁ',
    4: 'לְאַרְבַּע',
    5: 'לְחָמֵשׁ',
    6: 'לְשֵׁשׁ',
    7: 'לְשֶׁבַע',
    8: 'לִשְׁמוֹנֶה',
    9: 'לְתֵשַׁע',
    10: 'לְעֶשֶׂר',
    11: 'לְאַחַת עֶשְׂרֵה',
    12: 'לִשְׁתֵּים עֶשְׂרֵה'
}

# Minute units (1-9) for compound numbers
MINUTE_UNITS = {
    1: 'אַחַת',
    2: 'שְׁתַּיִם',
    3: 'שָׁלוֹשׁ',
    4: 'אַרְבַּע',
    5: 'חָמֵשׁ',
    6: 'שֵׁשׁ',
    7: 'שֶׁבַע',
    8: 'שְׁמוֹנֶה',
    9: 'תֵּשַׁע'
}

# Time of day phrases
TIME_OF_DAY = {
    'night': 'בַּלַּיְלָה',
    'early_morning': 'לִפְנוֹת בּוֹקֶר',
    'morning': 'בַּבֹּקֶר',
    'afternoon': 'אַחַר הַצָּהֳרַיִם',
    'evening': 'בָּעֶרֶב'
}


def get_time_of_day(hour24: int, minute: int) -> str:
    """Get time of day phrase based on 24h hour."""
    if hour24 == 0 and minute == 0:
        return ''  # midnight
    if hour24 == 12 and minute == 0:
        return ''  # noon

    if 0 <= hour24 < 5:
        return TIME_OF_DAY['night']
    if hour24 == 5:
        return TIME_OF_DAY['early_morning']
    if 6 <= hour24 < 12:
        return TIME_OF_DAY['morning']
    if 12 <= hour24 < 17:
        return TIME_OF_DAY['afternoon']
    if 17 <= hour24 < 21:
        return TIME_OF_DAY['evening']
    return TIME_OF_DAY['night']  # 21-23


def get_hour_12(hour24: int) -> int:
    """Convert 24h to 12h format."""
    if hour24 == 0:
        return 12
    if hour24 > 12:
        return hour24 - 12
    return hour24


def is_to_form(minute: int) -> bool:
    """Check if this minute uses 'to' form."""
    return minute in [35, 40, 45, 50, 55, 59]


def format_minutes(minute: int) -> str:
    """Format minutes for forward counting."""
    if minute == 0:
        return ''
    if minute == 1:
        return 'וְדַקָּה'
    if minute == 2:
        return 'וּשְׁתֵּי דַּקּוֹת'
    if minute == 3:
        return 'וְשָׁלוֹשׁ דַּקּוֹת'
    if minute == 4:
        return 'וְאַרְבַּע דַּקּוֹת'
    if minute == 5:
        return 'וַחֲמִשָּׁה'
    if minute == 6:
        return 'וְשֵׁשׁ דַּקּוֹת'
    if minute == 7:
        return 'וְשֶׁבַע דַּקּוֹת'
    if minute == 8:
        return 'וּשְׁמוֹנֶה דַּקּוֹת'
    if minute == 9:
        return 'וְתֵשַׁע דַּקּוֹת'
    if minute == 10:
        return 'וַעֲשָׂרָה'
    if minute == 11:
        return 'וְאַחַת עֶשְׂרֵה דַּקּוֹת'
    if minute == 12:
        return 'וּשְׁתֵּים עֶשְׂרֵה דַּקּוֹת'
    if minute == 13:
        return 'וּשְׁלוֹשׁ עֶשְׂרֵה דַּקּוֹת'
    if minute == 14:
        return 'וְאַרְבַּע עֶשְׂרֵה דַּקּוֹת'
    if minute == 15:
        return 'וָרֶבַע'
    if minute == 16:
        return 'וְשֵׁשׁ עֶשְׂרֵה דַּקּוֹת'
    if minute == 17:
        return 'וּשְׁבַע עֶשְׂרֵה דַּקּוֹת'
    if minute == 18:
        return 'וּשְׁמוֹנֶה עֶשְׂרֵה דַּקּוֹת'
    if minute == 19:
        return 'וְתִשְׁעָה עֶשְׂרֵה דַּקּוֹת'
    if minute == 20:
        return 'וְעֶשְׂרִים'
    if minute == 30:
        return 'וָחֵצִי'

    # 21-29: עֶשְׂרִים וְ[unit]
    if 21 <= minute <= 29:
        unit = minute - 20
        return 'עֶשְׂרִים וְ' + MINUTE_UNITS[unit]

    # 31-34, 36-39: שְׁלוֹשׁים וְ[unit]
    if 31 <= minute <= 34 or 36 <= minute <= 39:
        unit = minute - 30
        return 'שְׁלוֹשׁים וְ' + MINUTE_UNITS[unit]

    # 41-44, 46-49: אַרְבָּעִים וְ[unit]
    if 41 <= minute <= 44 or 46 <= minute <= 49:
        unit = minute - 40
        return 'אַרְבָּעִים וְ' + MINUTE_UNITS[unit]

    # 51-54, 56-58: חֲמִשִּׁים וְ[unit]
    if 51 <= minute <= 54 or 56 <= minute <= 58:
        unit = minute - 50
        return 'חֲמִשִּׁים וְ' + MINUTE_UNITS[unit]

    return ''


def get_to_phrase(minute: int) -> str:
    """Get 'to' form phrase for the given minute."""
    phrases = {
        35: 'עֶשְׂרִים וַחֲמִשָּׁה',
        40: 'עֶשְׂרִים',
        45: 'רֶבַע',
        50: 'עֲשָׂרָה',
        55: 'חֲמִשָּׁה',
        59: 'דַּקָּה'
    }
    return phrases.get(minute, '')


def get_time_string(hour24: int, minute: int) -> str:
    """Get the full Hebrew time string."""
    # Special case: midnight
    if hour24 == 0 and minute == 0:
        return 'חֲצוֹת'

    # Special case: noon
    if hour24 == 12 and minute == 0:
        return 'צָהֳרַיִם'

    time_of_day = get_time_of_day(hour24, minute)
    hour12 = get_hour_12(hour24)

    # "To" form
    if is_to_form(minute):
        next_hour = 1 if hour12 == 12 else hour12 + 1
        to_phrase = get_to_phrase(minute)
        next_hour_word = TO_HOURS[next_hour]

        parts = [to_phrase, next_hour_word]
        if time_of_day:
            parts.append(time_of_day)
        return ' '.join(parts)

    # Forward form
    hour_word = HOURS[hour12]
    minute_phrase = format_minutes(minute)

    parts = [hour_word]
    if minute_phrase:
        parts.append(minute_phrase)
    if time_of_day:
        parts.append(time_of_day)
    return ' '.join(parts)


# For testing
if __name__ == '__main__':
    import datetime

    # Test current time
    now = datetime.datetime.now()
    print(f"Current time: {now.hour}:{now.minute:02d}")
    print(f"Hebrew: {get_time_string(now.hour, now.minute)}")
    print()

    # Test various times
    test_times = [
        (0, 0),   # midnight
        (12, 0),  # noon
        (9, 0),   # 9:00 AM
        (9, 15),  # 9:15 AM
        (9, 30),  # 9:30 AM
        (9, 45),  # quarter to 10
        (14, 35), # 25 to 3 PM
        (23, 59), # 1 minute to midnight
    ]

    for hour, minute in test_times:
        print(f"{hour:02d}:{minute:02d} -> {get_time_string(hour, minute)}")
